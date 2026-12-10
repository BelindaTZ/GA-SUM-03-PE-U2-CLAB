package com.clab.reservas.service;

import com.clab.reservas.dto.CancelarReservaRequest;
import com.clab.reservas.dto.CrearReservaRequest;
import com.clab.reservas.dto.PaginaReservasResponse;
import com.clab.reservas.dto.ReservaResponse;

import com.clab.reservas.exception.ApiException;

import com.clab.reservas.model.EstadoReserva;
import com.clab.reservas.model.Reserva;

import com.clab.reservas.repository.BloqueoHorarioRepository;
import com.clab.reservas.repository.LaboratorioRepository;
import com.clab.reservas.repository.ReservaRepository;

import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalTime;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;

@Service
public class ReservaService {

    private final ReservaRepository reservaRepository;
    private final LaboratorioRepository laboratorioRepository;
    private final BloqueoHorarioRepository bloqueoRepository;

    private static final List<EstadoReserva> ESTADOS_ACTIVOS =
        List.of(
            EstadoReserva.PENDIENTE,
            EstadoReserva.CONFIRMADA
        );

    public ReservaService(
            ReservaRepository reservaRepository,
            LaboratorioRepository laboratorioRepository,
            BloqueoHorarioRepository bloqueoRepository) {

        this.reservaRepository = reservaRepository;
        this.laboratorioRepository = laboratorioRepository;
        this.bloqueoRepository = bloqueoRepository;
    }

    @Transactional
    public ReservaResponse crear(
            CrearReservaRequest request,
            Long idUsuario) {

        LocalTime inicio = LocalTime.parse(request.horaInicio());
        LocalTime fin = LocalTime.parse(request.horaFin());

        if (!fin.isAfter(inicio)) {
            throw new ApiException(
                HttpStatus.BAD_REQUEST,
                "SOLICITUD_INVALIDA",
                "La hora de fin debe ser posterior a la hora de inicio."
            );
        }

        laboratorioRepository
            .buscarConBloqueo(request.idLaboratorio())
            .orElseThrow(() -> new ApiException(
                HttpStatus.NOT_FOUND,
                "LABORATORIO_NO_ENCONTRADO",
                "El laboratorio solicitado no existe."
            ));

        long reservasSolapadas =
            reservaRepository.contarSolapamientos(
                request.idLaboratorio(),
                request.fechaReserva(),
                inicio,
                fin,
                ESTADOS_ACTIVOS
            );

        long bloqueosVigentes =
            bloqueoRepository.contarBloqueosVigentes(
                request.idLaboratorio(),
                request.fechaReserva(),
                inicio,
                fin
            );

        if (reservasSolapadas > 0 || bloqueosVigentes > 0) {
            throw new ApiException(
                HttpStatus.CONFLICT,
                "HORARIO_NO_DISPONIBLE",
                "El horario solicitado coincide con una "
                    + "reserva o bloqueo vigente."
            );
        }

        Reserva reserva = new Reserva(
            request.idLaboratorio(),
            idUsuario,
            request.fechaReserva(),
            inicio,
            fin,
            request.motivo().strip()
        );

        Reserva guardada = reservaRepository.saveAndFlush(reserva);

        return ReservaResponse.desdeEntidad(guardada);
    }

    @Transactional(readOnly = true)
    public ReservaResponse consultar(
            Long idReserva,
            Long idUsuario) {

        Reserva reserva = reservaRepository
            .findByIdReservaAndIdUsuario(idReserva, idUsuario)
            .orElseThrow(this::reservaNoEncontrada);

        return ReservaResponse.desdeEntidad(reserva);
    }

    @Transactional(readOnly = true)
    public PaginaReservasResponse listar(
            Long idUsuario,
            int page,
            int size) {

        if (page < 1 || size < 1 || size > 100) {
            throw new ApiException(
                HttpStatus.BAD_REQUEST,
                "SOLICITUD_INVALIDA",
                "page debe ser mayor o igual a 1 y "
                    + "size debe estar entre 1 y 100."
            );
        }

        PageRequest paginacion = PageRequest.of(
            page - 1,
            size,
            Sort.by(
                Sort.Direction.DESC,
                "idReserva"
            )
        );

        return PaginaReservasResponse.desdePagina(
            reservaRepository.findByIdUsuario(
                idUsuario,
                paginacion
            )
        );
    }

    @Transactional
    public ReservaResponse cancelar(
            Long idReserva,
            CancelarReservaRequest request,
            Long idUsuario) {

        Reserva reserva = reservaRepository
            .findById(idReserva)
            .orElseThrow(this::reservaNoEncontrada);

        if (!reserva.getIdUsuario().equals(idUsuario)) {
            throw new ApiException(
                HttpStatus.FORBIDDEN,
                "ACCESO_DENEGADO",
                "No tiene permiso para cancelar esta reserva."
            );
        }

        if (!ESTADOS_ACTIVOS.contains(reserva.getEstado())) {
            throw new ApiException(
                HttpStatus.CONFLICT,
                "ESTADO_RESERVA_INVALIDO",
                "La reserva no se encuentra pendiente ni confirmada."
            );
        }

        reserva.cancelar(
            request.motivoCancelacion().strip(),
            idUsuario,
            OffsetDateTime.now(ZoneOffset.UTC)
        );

        Reserva actualizada =
            reservaRepository.saveAndFlush(reserva);

        return ReservaResponse.desdeEntidad(actualizada);
    }

    private ApiException reservaNoEncontrada() {

        return new ApiException(
            HttpStatus.NOT_FOUND,
            "RESERVA_NO_ENCONTRADA",
            "La reserva solicitada no existe."
        );
    }
}