package com.clab.reservas.dto;

import com.clab.reservas.model.Reserva;

import org.springframework.data.domain.Page;

import java.util.List;

public record PaginaReservasResponse(

    int page,
    int size,
    long total,
    List<ReservaResponse> items

) {

    public static PaginaReservasResponse desdePagina(
            Page<Reserva> pagina) {

        return new PaginaReservasResponse(
            pagina.getNumber() + 1,
            pagina.getSize(),
            pagina.getTotalElements(),
            pagina.getContent()
                .stream()
                .map(ReservaResponse::desdeEntidad)
                .toList()
        );
    }
}