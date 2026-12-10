package com.clab.reservas.repository;

import com.clab.reservas.model.EstadoReserva;
import com.clab.reservas.model.Reserva;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.time.LocalTime;
import java.util.Collection;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import java.util.Optional;

@Repository
public interface ReservaRepository
        extends JpaRepository<Reserva, Long> {

    @Query("""
        SELECT COUNT(r)
        FROM Reserva r
        WHERE r.idLaboratorio = :idLaboratorio
          AND r.fechaReserva = :fechaReserva
          AND r.estado IN :estados
          AND r.horaInicio < :horaFin
          AND r.horaFin > :horaInicio
        """)
    long contarSolapamientos(
        @Param("idLaboratorio") Long idLaboratorio,
        @Param("fechaReserva") LocalDate fechaReserva,
        @Param("horaInicio") LocalTime horaInicio,
        @Param("horaFin") LocalTime horaFin,
        @Param("estados") Collection<EstadoReserva> estados
    );
    Page<Reserva> findByIdUsuario(
    Long idUsuario,
    Pageable pageable
    );

    Optional<Reserva> findByIdReservaAndIdUsuario(
        Long idReserva,
        Long idUsuario
    );
}