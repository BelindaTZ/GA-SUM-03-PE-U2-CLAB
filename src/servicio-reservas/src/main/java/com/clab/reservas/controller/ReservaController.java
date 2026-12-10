package com.clab.reservas.controller;

import com.clab.reservas.dto.CancelarReservaRequest;
import com.clab.reservas.dto.CrearReservaRequest;
import com.clab.reservas.dto.PaginaReservasResponse;
import com.clab.reservas.dto.ReservaResponse;
import com.clab.reservas.exception.ApiException;
import com.clab.reservas.service.ReservaService;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Positive;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;

import java.net.URI;

@RestController
@RequestMapping("/api/v1/reservas")
public class ReservaController {

    private final ReservaService reservaService;

    public ReservaController(ReservaService reservaService) {
        this.reservaService = reservaService;
    }

    @PostMapping
    public ResponseEntity<ReservaResponse> crear(
            @Valid @RequestBody CrearReservaRequest request,
            @AuthenticationPrincipal Jwt jwt) {

        Long idUsuario = obtenerIdUsuario(jwt);

        ReservaResponse respuesta =
            reservaService.crear(request, idUsuario);

        URI ubicacion = URI.create(
            "/api/v1/reservas/" + respuesta.idReserva()
        );

        return ResponseEntity.created(ubicacion)
            .body(respuesta);
    }

    @GetMapping
    public ResponseEntity<PaginaReservasResponse> listar(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "10") int size,
            @AuthenticationPrincipal Jwt jwt) {

        Long idUsuario = obtenerIdUsuario(jwt);

        return ResponseEntity.ok(
            reservaService.listar(idUsuario, page, size)
        );
    }

    @GetMapping("/{id}")
    public ResponseEntity<ReservaResponse> consultar(
            @PathVariable @Positive Long id,
            @AuthenticationPrincipal Jwt jwt) {

        Long idUsuario = obtenerIdUsuario(jwt);

        return ResponseEntity.ok(
            reservaService.consultar(id, idUsuario)
        );
    }

    @PatchMapping("/{id}")
    public ResponseEntity<ReservaResponse> cancelar(
            @PathVariable @Positive Long id,
            @Valid @RequestBody CancelarReservaRequest request,
            @AuthenticationPrincipal Jwt jwt) {

        Long idUsuario = obtenerIdUsuario(jwt);

        return ResponseEntity.ok(
            reservaService.cancelar(id, request, idUsuario)
        );
    }

    private Long obtenerIdUsuario(Jwt jwt) {

        if (jwt == null || jwt.getSubject() == null) {
            throw tokenInvalido();
        }

        try {
            Long idUsuario = Long.valueOf(jwt.getSubject());

            if (idUsuario <= 0) {
                throw tokenInvalido();
            }

            return idUsuario;

        } catch (NumberFormatException ex) {
            throw tokenInvalido();
        }
    }

    private ApiException tokenInvalido() {

        return new ApiException(
            HttpStatus.UNAUTHORIZED,
            "NO_AUTENTICADO",
            "Se requiere un token de sesion valido."
        );
    }
}