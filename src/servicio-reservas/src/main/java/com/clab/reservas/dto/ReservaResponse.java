package com.clab.reservas.dto;

import com.clab.reservas.model.EstadoReserva;
import com.clab.reservas.model.Reserva;
import com.fasterxml.jackson.annotation.JsonInclude;

import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.time.format.DateTimeFormatter;

@JsonInclude(JsonInclude.Include.NON_NULL)
public record ReservaResponse(

    Long idReserva,
    Long idLaboratorio,
    Long idUsuario,
    LocalDate fechaReserva,
    String horaInicio,
    String horaFin,
    String motivo,
    EstadoReserva estado,
    String motivoCancelacion,
    OffsetDateTime fechaCancelacion,
    Long canceladaPor

) {

    private static final DateTimeFormatter FORMATO_HORA =
        DateTimeFormatter.ofPattern("HH:mm");

    public static ReservaResponse desdeEntidad(Reserva reserva) {

        return new ReservaResponse(
            reserva.getIdReserva(),
            reserva.getIdLaboratorio(),
            reserva.getIdUsuario(),
            reserva.getFechaReserva(),
            reserva.getHoraInicio().format(FORMATO_HORA),
            reserva.getHoraFin().format(FORMATO_HORA),
            reserva.getMotivo(),
            reserva.getEstado(),
            reserva.getMotivoCancelacion(),
            reserva.getFechaCancelacion(),
            reserva.getCanceladaPor()
        );
    }
}