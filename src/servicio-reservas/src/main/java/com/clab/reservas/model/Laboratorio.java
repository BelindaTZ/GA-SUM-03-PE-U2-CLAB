package com.clab.reservas.model;

import jakarta.persistence.*;

@Entity
@Table(name = "laboratorios")
public class Laboratorio {

    @Id
    @Column(name = "id_laboratorio")
    private Long idLaboratorio;

    @Column(nullable = false, length = 150)
    private String nombre;

    protected Laboratorio() {
    }

    public Laboratorio(Long idLaboratorio, String nombre) {
        this.idLaboratorio = idLaboratorio;
        this.nombre = nombre;
    }

    public Long getIdLaboratorio() {
        return idLaboratorio;
    }

    public String getNombre() {
        return nombre;
    }
}