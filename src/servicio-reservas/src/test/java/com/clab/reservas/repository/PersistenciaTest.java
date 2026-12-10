package com.clab.reservas.repository;

import com.clab.reservas.model.BloqueoHorario;
import com.clab.reservas.model.EstadoReserva;
import com.clab.reservas.model.Laboratorio;
import com.clab.reservas.model.Reserva;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.data.domain.PageRequest;

import java.time.LocalDate;
import java.time.LocalTime;
import java.time.OffsetDateTime;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

@DataJpaTest
@ActiveProfiles("test")
class PersistenciaTest {

    @Autowired
    private ReservaRepository reservaRepository;

    @Autowired
    private LaboratorioRepository laboratorioRepository;

    @Autowired
    private BloqueoHorarioRepository bloqueoRepository;

    private static final LocalDate FECHA =
        LocalDate.of(2026, 12, 10);

    private static final List<EstadoReserva> ESTADOS_ACTIVOS =
        List.of(
            EstadoReserva.PENDIENTE,
            EstadoReserva.CONFIRMADA
        );

    @BeforeEach
    void prepararDatos() {
        laboratorioRepository.save(
            new Laboratorio(3L, "Laboratorio de prueba")
        );
    }

    private Reserva crearReserva() {
        return reservaRepository.saveAndFlush(
            new Reserva(
                3L,
                42L,
                FECHA,
                LocalTime.of(9, 0),
                LocalTime.of(11, 0),
                "Practica de redes"
            )
        );
    }

    @Test
    void guardarYConsultarReserva() {
        Reserva reserva = crearReserva();

        assertNotNull(reserva.getIdReserva());

        Reserva encontrada = reservaRepository
            .findById(reserva.getIdReserva())
            .orElseThrow();

        assertEquals(3L, encontrada.getIdLaboratorio());
        assertEquals(42L, encontrada.getIdUsuario());
        assertEquals(
            EstadoReserva.CONFIRMADA,
            encontrada.getEstado()
        );
    }

    @Test
    void detectarSolapamientoDeReservas() {
        crearReserva();

        long conflictos = reservaRepository.contarSolapamientos(
            3L,
            FECHA,
            LocalTime.of(10, 0),
            LocalTime.of(12, 0),
            ESTADOS_ACTIVOS
        );

        assertEquals(1L, conflictos);
    }

    @Test
    void permitirHorariosConsecutivos() {
        crearReserva();

        long conflictos = reservaRepository.contarSolapamientos(
            3L,
            FECHA,
            LocalTime.of(11, 0),
            LocalTime.of(12, 0),
            ESTADOS_ACTIVOS
        );

        assertEquals(0L, conflictos);
    }

    @Test
    void reservaCanceladaLiberaHorario() {
        Reserva reserva = crearReserva();

        reserva.cancelar(
            "Reprogramacion de practica",
            42L,
            OffsetDateTime.now()
        );

        reservaRepository.saveAndFlush(reserva);

        long conflictos = reservaRepository.contarSolapamientos(
            3L,
            FECHA,
            LocalTime.of(9, 0),
            LocalTime.of(11, 0),
            ESTADOS_ACTIVOS
        );

        assertEquals(0L, conflictos);

        Reserva cancelada = reservaRepository
            .findById(reserva.getIdReserva())
            .orElseThrow();

        assertEquals(
            EstadoReserva.CANCELADA,
            cancelada.getEstado()
        );

        assertEquals(42L, cancelada.getCanceladaPor());
        assertNotNull(cancelada.getFechaCancelacion());
        assertEquals(
            "Reprogramacion de practica",
            cancelada.getMotivoCancelacion()
        );
    }

    @Test
    void detectarBloqueoHorarioVigente() {
        bloqueoRepository.saveAndFlush(
            new BloqueoHorario(
                3L,
                FECHA,
                LocalTime.of(12, 0),
                LocalTime.of(14, 0),
                "Mantenimiento"
            )
        );

        long conflictos = bloqueoRepository
            .contarBloqueosVigentes(
                3L,
                FECHA,
                LocalTime.of(13, 0),
                LocalTime.of(15, 0)
            );

        assertEquals(1L, conflictos);
    }

    @Test
    void consultarLaboratorioConBloqueo() {
        assertTrue(
            laboratorioRepository.buscarConBloqueo(3L)
                .isPresent()
        );

        assertTrue(
            laboratorioRepository.buscarConBloqueo(999L)
                .isEmpty()
        );
    }

    @Test
    void consultarReservasPaginadas() {
        crearReserva();

        var pagina = reservaRepository.findAll(
            PageRequest.of(0, 10)
        );

        assertEquals(1L, pagina.getTotalElements());
        assertEquals(1, pagina.getContent().size());

        var paginaVacia = reservaRepository.findAll(
            PageRequest.of(1, 10)
        );

        assertTrue(paginaVacia.getContent().isEmpty());
    }
}