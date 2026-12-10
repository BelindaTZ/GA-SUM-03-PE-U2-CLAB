package com.clab.reservas.repository;

import com.clab.reservas.model.Laboratorio;

import jakarta.persistence.LockModeType;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.Optional;

@Repository
public interface LaboratorioRepository
        extends JpaRepository<Laboratorio, Long> {

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("""
        SELECT l
        FROM Laboratorio l
        WHERE l.idLaboratorio = :idLaboratorio
        """)
    Optional<Laboratorio> buscarConBloqueo(
        @Param("idLaboratorio") Long idLaboratorio
    );
}