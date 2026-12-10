package com.clab.reservas.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Positive;

import java.time.LocalDate;

public record CrearReservaRequest(

    @NotNull(message = "El laboratorio es obligatorio.")
    @Positive(message = "El identificador debe ser mayor que cero.")
    Long idLaboratorio,

    @NotNull(message = "La fecha de reserva es obligatoria.")
    LocalDate fechaReserva,

    @NotBlank(message = "La hora de inicio es obligatoria.")
    @Pattern(
        regexp = "^([01][0-9]|2[0-3]):[0-5][0-9]$",
        message = "La hora de inicio debe tener formato HH:mm."
    )
    String horaInicio,

    @NotBlank(message = "La hora de fin es obligatoria.")
    @Pattern(
        regexp = "^([01][0-9]|2[0-3]):[0-5][0-9]$",
        message = "La hora de fin debe tener formato HH:mm."
    )
    String horaFin,

    @NotBlank(message = "El motivo de la reserva es obligatorio.")
    String motivo

) {
}