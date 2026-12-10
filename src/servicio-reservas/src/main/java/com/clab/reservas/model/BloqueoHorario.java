package com.clab.reservas.model;

import jakarta.persistence.*;
import java.time.LocalDate;
import java.time.LocalTime;

@Entity
@Table(name = "bloqueos_horarios")
public class BloqueoHorario {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "id_bloqueo")
    private Long idBloqueo;

    @Column(name = "id_laboratorio", nullable = false)
    private Long idLaboratorio;

    @Column(name = "fecha_bloqueo", nullable = false)
    private LocalDate fechaBloqueo;

    @Column(name = "hora_inicio", nullable = false)
    private LocalTime horaInicio;

    @Column(name = "hora_fin", nullable = false)
    private LocalTime horaFin;

    @Column(nullable = false, columnDefinition = "TEXT")
    private String motivo;

    @Column(nullable = false)
    private boolean activo;

    protected BloqueoHorario() {
    }

    public BloqueoHorario(
            Long idLaboratorio,
            LocalDate fechaBloqueo,
            LocalTime horaInicio,
            LocalTime horaFin,
            String motivo) {

        this.idLaboratorio = idLaboratorio;
        this.fechaBloqueo = fechaBloqueo;
        this.horaInicio = horaInicio;
        this.horaFin = horaFin;
        this.motivo = motivo;
        this.activo = true;
    }

    public Long getIdBloqueo() {
        return idBloqueo;
    }

    public Long getIdLaboratorio() {
        return idLaboratorio;
    }

    public LocalDate getFechaBloqueo() {
        return fechaBloqueo;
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

    public boolean isActivo() {
        return activo;
    }
}