package com.clab.reservas.model;

import jakarta.persistence.*;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.OffsetDateTime;

@Entity
@Table(name = "reservas")
public class Reserva {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "id_reserva")
    private Long idReserva;

    @Column(name = "id_laboratorio", nullable = false)
    private Long idLaboratorio;

    @Column(name = "id_usuario", nullable = false)
    private Long idUsuario;

    @Column(name = "fecha_reserva", nullable = false)
    private LocalDate fechaReserva;

    @Column(name = "hora_inicio", nullable = false)
    private LocalTime horaInicio;

    @Column(name = "hora_fin", nullable = false)
    private LocalTime horaFin;

    @Column(nullable = false, columnDefinition = "TEXT")
    private String motivo;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private EstadoReserva estado;

    @Column(name = "motivo_cancelacion", length = 500)
    private String motivoCancelacion;

    @Column(name = "fecha_cancelacion")
    private OffsetDateTime fechaCancelacion;

    @Column(name = "cancelada_por")
    private Long canceladaPor;

    @Version
    @Column(nullable = false)
    private Long version;

    protected Reserva() {
    }

    public Reserva(
            Long idLaboratorio,
            Long idUsuario,
            LocalDate fechaReserva,
            LocalTime horaInicio,
            LocalTime horaFin,
            String motivo) {

        this.idLaboratorio = idLaboratorio;
        this.idUsuario = idUsuario;
        this.fechaReserva = fechaReserva;
        this.horaInicio = horaInicio;
        this.horaFin = horaFin;
        this.motivo = motivo;
        this.estado = EstadoReserva.CONFIRMADA;
    }

    public void cancelar(
            String motivoCancelacion,
            Long canceladaPor,
            OffsetDateTime fechaCancelacion) {

        if (estado != EstadoReserva.PENDIENTE
                && estado != EstadoReserva.CONFIRMADA) {
            throw new IllegalStateException(
                "La reserva no puede cancelarse."
            );
        }

        this.estado = EstadoReserva.CANCELADA;
        this.motivoCancelacion = motivoCancelacion;
        this.canceladaPor = canceladaPor;
        this.fechaCancelacion = fechaCancelacion;
    }

    public Long getIdReserva() {
        return idReserva;
    }

    public Long getIdLaboratorio() {
        return idLaboratorio;
    }

    public Long getIdUsuario() {
        return idUsuario;
    }

    public LocalDate getFechaReserva() {
        return fechaReserva;
    }

    public LocalTime getHoraInicio() {
        return horaInicio;
    }

    public LocalTime getHoraFin() {
        return horaFin;
    }

    public String getMotivo() {
        return motivo;
    }

    public EstadoReserva getEstado() {
        return estado;
    }

    public String getMotivoCancelacion() {
        return motivoCancelacion;
    }

    public OffsetDateTime getFechaCancelacion() {
        return fechaCancelacion;
    }

    public Long getCanceladaPor() {
        return canceladaPor;
    }
}