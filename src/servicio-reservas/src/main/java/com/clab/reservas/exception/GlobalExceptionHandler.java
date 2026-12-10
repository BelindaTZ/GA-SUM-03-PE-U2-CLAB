package com.clab.reservas.exception;

import com.clab.reservas.dto.ErrorResponse;
import com.clab.reservas.dto.ErrorResponse.DetalleError;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import org.springframework.dao.DataAccessResourceFailureException;
import org.springframework.dao.OptimisticLockingFailureException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.transaction.CannotCreateTransactionException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.method.annotation.HandlerMethodValidationException;

import java.util.List;

@RestControllerAdvice
public class GlobalExceptionHandler {

    private static final Logger LOGGER =
        LoggerFactory.getLogger(GlobalExceptionHandler.class);

    @ExceptionHandler(ApiException.class)
    public ResponseEntity<ErrorResponse> manejarErrorNegocio(
            ApiException ex) {

        return ResponseEntity.status(ex.getStatus())
            .body(ErrorResponse.crear(
                ex.getCodigo(),
                ex.getMessage()
            ));
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> manejarValidacion(
            MethodArgumentNotValidException ex) {

        List<DetalleError> detalles = ex.getBindingResult()
            .getFieldErrors()
            .stream()
            .map(error -> new DetalleError(
                error.getField(),
                error.getDefaultMessage()
            ))
            .toList();

        return ResponseEntity.badRequest()
            .body(ErrorResponse.crear(
                "SOLICITUD_INVALIDA",
                "Los datos enviados no son validos.",
                detalles
            ));
    }

    @ExceptionHandler({
        HttpMessageNotReadableException.class,
        MethodArgumentTypeMismatchException.class,
        MissingServletRequestParameterException.class,
        HandlerMethodValidationException.class
    })
    public ResponseEntity<ErrorResponse> manejarSolicitudInvalida(
            Exception ex) {

        return ResponseEntity.badRequest()
            .body(ErrorResponse.crear(
                "SOLICITUD_INVALIDA",
                "El cuerpo o los parametros de la solicitud "
                    + "no son validos."
            ));
    }

    @ExceptionHandler(OptimisticLockingFailureException.class)
    public ResponseEntity<ErrorResponse> manejarConflictoConcurrente(
            OptimisticLockingFailureException ex) {

        return ResponseEntity.status(HttpStatus.CONFLICT)
            .body(ErrorResponse.crear(
                "CONFLICTO_CONCURRENTE",
                "La reserva fue modificada por otra solicitud. "
                    + "Consulte su estado nuevamente."
            ));
    }

    @ExceptionHandler({
        DataAccessResourceFailureException.class,
        CannotCreateTransactionException.class
    })
    public ResponseEntity<ErrorResponse> manejarDependenciaNoDisponible(
            Exception ex) {

        ErrorResponse error = ErrorResponse.crear(
            "DEPENDENCIA_NO_DISPONIBLE",
            "Un servicio requerido no esta disponible. "
                + "Intente mas tarde."
        );

        LOGGER.warn(
            "Dependencia no disponible. correlacionId={}",
            error.correlacionId(),
            ex
        );

        return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
            .body(error);
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> manejarErrorInterno(
            Exception ex) throws Exception {

        if (ex instanceof org.springframework.web.ErrorResponse
                || ex instanceof
                    org.springframework.security.access.AccessDeniedException
                || ex instanceof
                    org.springframework.security.core.AuthenticationException) {
            throw ex;
        }

        ErrorResponse error = ErrorResponse.crear(
            "ERROR_INTERNO",
            "Ocurrio un error inesperado."
        );

        LOGGER.error(
            "Error interno. correlacionId={}",
            error.correlacionId(),
            ex
        );

        return ResponseEntity.status(
            HttpStatus.INTERNAL_SERVER_ERROR
        ).body(error);
    }
}