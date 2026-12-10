package com.clab.reservas.dto;

import com.fasterxml.jackson.annotation.JsonInclude;

import java.util.List;
import java.util.UUID;

@JsonInclude(JsonInclude.Include.NON_NULL)
public record ErrorResponse(

    String codigo,
    String mensaje,
    String correlacionId,
    List<DetalleError> detalles

) {

    public record DetalleError(
        String campo,
        String motivo
    ) {
    }

    public static ErrorResponse crear(
            String codigo,
            String mensaje) {

        return crear(codigo, mensaje, null);
    }

    public static ErrorResponse crear(
            String codigo,
            String mensaje,
            List<DetalleError> detalles) {

        return new ErrorResponse(
            codigo,
            mensaje,
            UUID.randomUUID().toString(),
            detalles
        );
    }
}