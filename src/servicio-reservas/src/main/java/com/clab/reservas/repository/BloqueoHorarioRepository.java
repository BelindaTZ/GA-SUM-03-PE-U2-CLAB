package com.clab.reservas.repository;

import com.clab.reservas.model.BloqueoHorario;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.time.LocalTime;

@Repository
public interface BloqueoHorarioRepository
        extends JpaRepository<BloqueoHorario, Long> {

    @Query("""
        SELECT COUNT(b)
        FROM BloqueoHorario b
        WHERE b.idLaboratorio = :idLaboratorio
          AND b.fechaBloqueo = :fecha
          AND b.activo = true
          AND b.horaInicio < :horaFin
          AND b.horaFin > :horaInicio
        """)
    long contarBloqueosVigentes(
        @Param("idLaboratorio") Long idLaboratorio,
        @Param("fecha") LocalDate fecha,
        @Param("horaInicio") LocalTime horaInicio,
        @Param("horaFin") LocalTime horaFin
    );
}