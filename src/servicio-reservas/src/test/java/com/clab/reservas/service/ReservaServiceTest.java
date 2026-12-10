package com.clab.reservas.service;

import com.clab.reservas.dto.CancelarReservaRequest;
import com.clab.reservas.dto.CrearReservaRequest;
import com.clab.reservas.dto.ReservaResponse;
import com.clab.reservas.exception.ApiException;
import com.clab.reservas.model.BloqueoHorario;
import com.clab.reservas.model.EstadoReserva;
import com.clab.reservas.model.Laboratorio;
import com.clab.reservas.repository.BloqueoHorarioRepository;
import com.clab.reservas.repository.LaboratorioRepository;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.HttpStatus;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.time.LocalTime;

import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest
@ActiveProfiles("test")
@Transactional
class ReservaServiceTest {

    @Autowired
    private ReservaService reservaService;

    @Autowired
    private LaboratorioRepository laboratorioRepository;

    @Autowired
    private BloqueoHorarioRepository bloqueoRepository;

    private static final Long USUARIO = 42L;
    private static final Long OTRO_USUARIO = 50L;

    private static final LocalDate FECHA =
        LocalDate.of(2026, 12, 10);

    @BeforeEach
    void prepararDatos() {

        laboratorioRepository.saveAndFlush(
            new Laboratorio(
                3L,
                "Laboratorio de prueba"
            )
        );
    }

    private CrearReservaRequest solicitud(
            Long laboratorio,
            String inicio,
            String fin) {

        return new CrearReservaRequest(
            laboratorio,
            FECHA,
            inicio,
            fin,
            "Practica de redes"
        );
    }

    private ReservaResponse crearReserva() {

        return reservaService.crear(
            solicitud(3L, "09:00", "11:00"),
            USUARIO
        );
    }

    @Test
    void crearReservaValida() {

        ReservaResponse reserva = crearReserva();

        assertNotNull(reserva.idReserva());
        assertEquals(USUARIO, reserva.idUsuario());
        assertEquals(3L, reserva.idLaboratorio());
        assertEquals(FECHA, reserva.fechaReserva());
        assertEquals("09:00", reserva.horaInicio());
        assertEquals("11:00", reserva.horaFin());
        assertEquals(
            EstadoReserva.CONFIRMADA,
            reserva.estado()
        );
    }

    @Test
    void rechazarHorarioInvalido() {

        ApiException error = assertThrows(
            ApiException.class,
            () -> reservaService.crear(
                solicitud(3L, "11:00", "09:00"),
                USUARIO
            )
        );

        assertEquals(HttpStatus.BAD_REQUEST, error.getStatus());
        assertEquals("SOLICITUD_INVALIDA", error.getCodigo());
    }

    @Test
    void rechazarLaboratorioInexistente() {

        ApiException error = assertThrows(
            ApiException.class,
            () -> reservaService.crear(
                solicitud(999L, "09:00", "11:00"),
                USUARIO
            )
        );

        assertEquals(HttpStatus.NOT_FOUND, error.getStatus());
        assertEquals(
            "LABORATORIO_NO_ENCONTRADO",
            error.getCodigo()
        );
    }

    @Test
    void rechazarReservasSolapadas() {

        crearReserva();

        ApiException error = assertThrows(
            ApiException.class,
            () -> reservaService.crear(
                solicitud(3L, "10:00", "12:00"),
                OTRO_USUARIO
            )
        );

        assertEquals(HttpStatus.CONFLICT, error.getStatus());
        assertEquals(
            "HORARIO_NO_DISPONIBLE",
            error.getCodigo()
        );
    }

    @Test
    void rechazarHorarioBloqueado() {

        bloqueoRepository.saveAndFlush(
            new BloqueoHorario(
                3L,
                FECHA,
                LocalTime.of(12, 0),
                LocalTime.of(14, 0),
                "Mantenimiento"
            )
        );

        ApiException error = assertThrows(
            ApiException.class,
            () -> reservaService.crear(
                solicitud(3L, "13:00", "15:00"),
                USUARIO
            )
        );

        assertEquals(HttpStatus.CONFLICT, error.getStatus());
        assertEquals(
            "HORARIO_NO_DISPONIBLE",
            error.getCodigo()
        );
    }

    @Test
    void permitirHorariosConsecutivos() {

        crearReserva();

        ReservaResponse segunda =
            reservaService.crear(
                solicitud(3L, "11:00", "12:00"),
                OTRO_USUARIO
            );

        assertNotNull(segunda.idReserva());
        assertEquals(
            EstadoReserva.CONFIRMADA,
            segunda.estado()
        );
    }

    @Test
    void consultarReservaPropia() {

        ReservaResponse creada = crearReserva();

        ReservaResponse encontrada =
            reservaService.consultar(
                creada.idReserva(),
                USUARIO
            );

        assertEquals(
            creada.idReserva(),
            encontrada.idReserva()
        );

        assertEquals(
            USUARIO,
            encontrada.idUsuario()
        );
    }

    @Test
    void rechazarConsultaDeReservaAjena() {

        ReservaResponse creada = crearReserva();

        ApiException error = assertThrows(
            ApiException.class,
            () -> reservaService.consultar(
                creada.idReserva(),
                OTRO_USUARIO
            )
        );

        assertEquals(HttpStatus.NOT_FOUND, error.getStatus());
        assertEquals(
            "RESERVA_NO_ENCONTRADA",
            error.getCodigo()
        );
    }

    @Test
    void listarUnicamenteReservasPropias() {

        crearReserva();

        reservaService.crear(
            solicitud(3L, "11:00", "12:00"),
            USUARIO
        );

        reservaService.crear(
            solicitud(3L, "12:00", "13:00"),
            OTRO_USUARIO
        );

        var pagina = reservaService.listar(
            USUARIO,
            1,
            10
        );

        assertEquals(1, pagina.page());
        assertEquals(10, pagina.size());
        assertEquals(2L, pagina.total());
        assertEquals(2, pagina.items().size());

        assertTrue(
            pagina.items().stream()
                .allMatch(r -> USUARIO.equals(r.idUsuario()))
        );

        assertTrue(
            pagina.items().get(0).idReserva()
                > pagina.items().get(1).idReserva()
        );
    }

    @Test
    void devolverPaginaVacia() {

        crearReserva();

        var pagina = reservaService.listar(
            USUARIO,
            2,
            10
        );

        assertEquals(2, pagina.page());
        assertEquals(1L, pagina.total());
        assertTrue(pagina.items().isEmpty());
    }

    @Test
    void rechazarPaginacionInvalida() {

        ApiException error = assertThrows(
            ApiException.class,
            () -> reservaService.listar(
                USUARIO,
                0,
                101
            )
        );

        assertEquals(HttpStatus.BAD_REQUEST, error.getStatus());
        assertEquals("SOLICITUD_INVALIDA", error.getCodigo());
    }

    @Test
    void cancelarReservaPropia() {

        ReservaResponse creada = crearReserva();

        ReservaResponse cancelada =
            reservaService.cancelar(
                creada.idReserva(),
                new CancelarReservaRequest(
                    "CANCELADA",
                    "Reprogramacion de practica"
                ),
                USUARIO
            );

        assertEquals(
            EstadoReserva.CANCELADA,
            cancelada.estado()
        );

        assertEquals(
            "Reprogramacion de practica",
            cancelada.motivoCancelacion()
        );

        assertEquals(
            USUARIO,
            cancelada.canceladaPor()
        );

        assertNotNull(cancelada.fechaCancelacion());

        ReservaResponse encontrada =
            reservaService.consultar(
                creada.idReserva(),
                USUARIO
            );

        assertEquals(
            EstadoReserva.CANCELADA,
            encontrada.estado()
        );
    }

    @Test
    void rechazarCancelacionDeReservaAjena() {

        ReservaResponse creada = crearReserva();

        ApiException error = assertThrows(
            ApiException.class,
            () -> reservaService.cancelar(
                creada.idReserva(),
                new CancelarReservaRequest(
                    "CANCELADA",
                    "Solicitud no autorizada"
                ),
                OTRO_USUARIO
            )
        );

        assertEquals(HttpStatus.FORBIDDEN, error.getStatus());
        assertEquals("ACCESO_DENEGADO", error.getCodigo());
    }

    @Test
    void rechazarCancelacionRepetida() {

        ReservaResponse creada = crearReserva();

        var solicitud = new CancelarReservaRequest(
            "CANCELADA",
            "Cambio de horario"
        );

        reservaService.cancelar(
            creada.idReserva(),
            solicitud,
            USUARIO
        );

        ApiException error = assertThrows(
            ApiException.class,
            () -> reservaService.cancelar(
                creada.idReserva(),
                solicitud,
                USUARIO
            )
        );

        assertEquals(HttpStatus.CONFLICT, error.getStatus());
        assertEquals(
            "ESTADO_RESERVA_INVALIDO",
            error.getCodigo()
        );
    }

    @Test
    void permitirNuevaReservaEnHorarioLiberado() {

        ReservaResponse creada = crearReserva();

        reservaService.cancelar(
            creada.idReserva(),
            new CancelarReservaRequest(
                "CANCELADA",
                "Cambio de horario"
            ),
            USUARIO
        );

        ReservaResponse nueva =
            reservaService.crear(
                solicitud(3L, "09:00", "11:00"),
                OTRO_USUARIO
            );

        assertNotNull(nueva.idReserva());

        assertNotEquals(
            creada.idReserva(),
            nueva.idReserva()
        );

        assertEquals(
            EstadoReserva.CONFIRMADA,
            nueva.estado()
        );
    }
}