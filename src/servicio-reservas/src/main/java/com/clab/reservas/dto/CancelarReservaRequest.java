package com.clab.reservas.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record CancelarReservaRequest(

    @NotBlank(message = "El estado es obligatorio.")
    @Pattern(
        regexp = "^CANCELADA$",
        message = "El unico estado permitido es CANCELADA."
    )
    String estado,

    @NotBlank(message = "El motivo de cancelacion es obligatorio.")
    @Size(
        max = 500,
        message = "El motivo no puede superar los 500 caracteres."
    )
    String motivoCancelacion

) {
}