package com.clab.reservas.controller;

import com.clab.reservas.model.Laboratorio;
import com.clab.reservas.repository.LaboratorioRepository;

import com.fasterxml.jackson.databind.ObjectMapper;

import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.JWSHeader;
import com.nimbusds.jose.crypto.MACSigner;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;

import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.Base64;
import java.util.Date;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
@Transactional
class ReservaApiTest {

    private static final String RUTA = "/api/v1/reservas";

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @Autowired
    private LaboratorioRepository laboratorioRepository;

    @Value("${clab.jwt.secret-base64}")
    private String secretoBase64;

    @BeforeEach
    void prepararDatos() {

        laboratorioRepository.saveAndFlush(
            new Laboratorio(
                3L,
                "Laboratorio de prueba"
            )
        );
    }

    private byte[] clave() {

        return Base64.getDecoder()
            .decode(secretoBase64);
    }

    private String generarToken(
            String usuario,
            String emisor,
            String audiencia,
            Instant expiracion,
            byte[] clave) throws Exception {

        JWTClaimsSet.Builder claims =
            new JWTClaimsSet.Builder()
                .subject(usuario)
                .issuer(emisor)
                .audience(audiencia)
                .issueTime(
                    Date.from(
                        Instant.now().minusSeconds(600)
                    )
                );

        if (expiracion != null) {
            claims.expirationTime(
                Date.from(expiracion)
            );
        }

        SignedJWT jwt = new SignedJWT(
            new JWSHeader(JWSAlgorithm.HS256),
            claims.build()
        );

        jwt.sign(new MACSigner(clave));

        return jwt.serialize();
    }

    private String tokenValido(String usuario)
            throws Exception {

        return generarToken(
            usuario,
            "clab-identidad-lab",
            "clab-reservas",
            Instant.now().plusSeconds(3600),
            clave()
        );
    }

    private String solicitudReserva(
            String inicio,
            String fin) {

        return """
            {
                "idLaboratorio": 3,
                "fechaReserva": "2026-12-10",
                "horaInicio": "%s",
                "horaFin": "%s",
                "motivo": "Practica de redes"
            }
            """.formatted(inicio, fin);
    }

    private String solicitudCancelacion() {

        return """
            {
                "estado": "CANCELADA",
                "motivoCancelacion": "Cambio de horario"
            }
            """;
    }

    private Long crearReserva(String token)
            throws Exception {

        String respuesta = mockMvc.perform(
                post(RUTA)
                    .header(
                        "Authorization",
                        "Bearer " + token
                    )
                    .contentType(MediaType.APPLICATION_JSON)
                    .content(
                        solicitudReserva("09:00", "11:00")
                    )
            )
            .andExpect(status().isCreated())
            .andExpect(jsonPath("$.idReserva").isNumber())
            .andExpect(jsonPath("$.estado")
                .value("CONFIRMADA"))
            .andReturn()
            .getResponse()
            .getContentAsString();

        return objectMapper.readTree(respuesta)
            .get("idReserva")
            .asLong();
    }

    @Test
    void crearReservaConJwtValido() throws Exception {

        mockMvc.perform(
                post(RUTA)
                    .header(
                        "Authorization",
                        "Bearer " + tokenValido("42")
                    )
                    .contentType(MediaType.APPLICATION_JSON)
                    .content(
                        solicitudReserva("09:00", "11:00")
                    )
            )
            .andExpect(status().isCreated())
            .andExpect(header().exists("Location"))
            .andExpect(jsonPath("$.idReserva").isNumber())
            .andExpect(jsonPath("$.idUsuario").value(42))
            .andExpect(jsonPath("$.idLaboratorio").value(3))
            .andExpect(jsonPath("$.fechaReserva")
                .value("2026-12-10"))
            .andExpect(jsonPath("$.horaInicio")
                .value("09:00"))
            .andExpect(jsonPath("$.horaFin")
                .value("11:00"))
            .andExpect(jsonPath("$.estado")
                .value("CONFIRMADA"))
            .andExpect(jsonPath("$.version")
                .doesNotExist())
            .andExpect(jsonPath("$.motivoCancelacion")
                .doesNotExist());
    }

    @Test
    void consultarReservaConJwtValido() throws Exception {

        String token = tokenValido("42");
        Long id = crearReserva(token);

        mockMvc.perform(
                get(RUTA + "/" + id)
                    .header(
                        "Authorization",
                        "Bearer " + token
                    )
            )
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.idReserva")
                .value(id.intValue()))
            .andExpect(jsonPath("$.idUsuario").value(42));
    }

    @Test
    void listarReservasPaginadas() throws Exception {

        String token = tokenValido("42");
        crearReserva(token);

        mockMvc.perform(
                get(RUTA)
                    .param("page", "1")
                    .param("size", "10")
                    .header(
                        "Authorization",
                        "Bearer " + token
                    )
            )
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.page").value(1))
            .andExpect(jsonPath("$.size").value(10))
            .andExpect(jsonPath("$.total").value(1))
            .andExpect(jsonPath("$.items").isArray())
            .andExpect(jsonPath("$.items.length()").value(1))
            .andExpect(jsonPath("$.items[0].idUsuario")
                .value(42));
    }

    @Test
    void cancelarReservaConJwtValido() throws Exception {

        String token = tokenValido("42");
        Long id = crearReserva(token);

        mockMvc.perform(
                patch(RUTA + "/" + id)
                    .header(
                        "Authorization",
                        "Bearer " + token
                    )
                    .contentType(MediaType.APPLICATION_JSON)
                    .content(solicitudCancelacion())
            )
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.estado")
                .value("CANCELADA"))
            .andExpect(jsonPath("$.motivoCancelacion")
                .value("Cambio de horario"))
            .andExpect(jsonPath("$.fechaCancelacion")
                .isNotEmpty())
            .andExpect(jsonPath("$.canceladaPor")
                .value(42));
    }

    @Test
    void rechazarCreacionSinToken() throws Exception {

        mockMvc.perform(
                post(RUTA)
                    .contentType(MediaType.APPLICATION_JSON)
                    .content(
                        solicitudReserva("09:00", "11:00")
                    )
            )
            .andExpect(status().isUnauthorized())
            .andExpect(jsonPath("$.codigo")
                .value("NO_AUTENTICADO"))
            .andExpect(jsonPath("$.correlacionId")
                .isNotEmpty());
    }

    @Test
    void rechazarTokenConFirmaIncorrecta() throws Exception {

        byte[] otraClave = clave();
        otraClave[0] ^= 1;

        String token = generarToken(
            "42",
            "clab-identidad-lab",
            "clab-reservas",
            Instant.now().plusSeconds(3600),
            otraClave
        );

        comprobarTokenRechazado(token);
    }

    @Test
    void rechazarTokenExpirado() throws Exception {

        String token = generarToken(
            "42",
            "clab-identidad-lab",
            "clab-reservas",
            Instant.now().minusSeconds(300),
            clave()
        );

        comprobarTokenRechazado(token);
    }

    @Test
    void rechazarTokenSinExpiracion() throws Exception {

        String token = generarToken(
            "42",
            "clab-identidad-lab",
            "clab-reservas",
            null,
            clave()
        );

        comprobarTokenRechazado(token);
    }

    @Test
    void rechazarEmisorIncorrecto() throws Exception {

        String token = generarToken(
            "42",
            "otro-emisor",
            "clab-reservas",
            Instant.now().plusSeconds(3600),
            clave()
        );

        comprobarTokenRechazado(token);
    }

    @Test
    void rechazarAudienciaIncorrecta() throws Exception {

        String token = generarToken(
            "42",
            "clab-identidad-lab",
            "otro-servicio",
            Instant.now().plusSeconds(3600),
            clave()
        );

        comprobarTokenRechazado(token);
    }

    @Test
    void rechazarUsuarioInvalido() throws Exception {

        comprobarTokenRechazado(
            tokenValido("usuario-invalido")
        );
    }

    @Test
    void rechazarTokenMalFormado() throws Exception {

        comprobarTokenRechazado("token-invalido");
    }

    private void comprobarTokenRechazado(String token)
            throws Exception {

        mockMvc.perform(
                get(RUTA)
                    .header(
                        "Authorization",
                        "Bearer " + token
                    )
            )
            .andExpect(status().isUnauthorized())
            .andExpect(jsonPath("$.codigo")
                .value("NO_AUTENTICADO"))
            .andExpect(jsonPath("$.mensaje").isNotEmpty())
            .andExpect(jsonPath("$.correlacionId")
                .isNotEmpty());
    }

    @Test
    void rechazarCancelacionDeReservaAjena()
            throws Exception {

        Long id = crearReserva(tokenValido("42"));

        mockMvc.perform(
                patch(RUTA + "/" + id)
                    .header(
                        "Authorization",
                        "Bearer " + tokenValido("50")
                    )
                    .contentType(MediaType.APPLICATION_JSON)
                    .content(solicitudCancelacion())
            )
            .andExpect(status().isForbidden())
            .andExpect(jsonPath("$.codigo")
                .value("ACCESO_DENEGADO"));
    }

    @Test
    void rechazarFormatoHorarioInvalido()
            throws Exception {

        mockMvc.perform(
                post(RUTA)
                    .header(
                        "Authorization",
                        "Bearer " + tokenValido("42")
                    )
                    .contentType(MediaType.APPLICATION_JSON)
                    .content(
                        solicitudReserva("9:00", "11:00")
                    )
            )
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.codigo")
                .value("SOLICITUD_INVALIDA"))
            .andExpect(jsonPath("$.detalles").isArray());
    }

    @Test
    void rechazarPropiedadesDesconocidas()
            throws Exception {

        String token = tokenValido("42");
        Long id = crearReserva(token);

        mockMvc.perform(
                patch(RUTA + "/" + id)
                    .header(
                        "Authorization",
                        "Bearer " + token
                    )
                    .contentType(MediaType.APPLICATION_JSON)
                    .content("""
                        {
                            "estado": "CANCELADA",
                            "motivoCancelacion": "Cambio",
                            "canceladaPor": 50
                        }
                        """)
            )
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.codigo")
                .value("SOLICITUD_INVALIDA"));
    }

    @Test
    void rechazarConflictoHorario() throws Exception {

        String token = tokenValido("42");
        crearReserva(token);

        mockMvc.perform(
                post(RUTA)
                    .header(
                        "Authorization",
                        "Bearer " + token
                    )
                    .contentType(MediaType.APPLICATION_JSON)
                    .content(
                        solicitudReserva("10:00", "12:00")
                    )
            )
            .andExpect(status().isConflict())
            .andExpect(jsonPath("$.codigo")
                .value("HORARIO_NO_DISPONIBLE"));
    }

    @Test
    void rechazarReservaInexistente() throws Exception {

        mockMvc.perform(
                get(RUTA + "/999999")
                    .header(
                        "Authorization",
                        "Bearer " + tokenValido("42")
                    )
            )
            .andExpect(status().isNotFound())
            .andExpect(jsonPath("$.codigo")
                .value("RESERVA_NO_ENCONTRADA"));
    }

    @Test
    void rechazarIdentificadorNegativo() throws Exception {

        mockMvc.perform(
                get(RUTA + "/-1")
                    .header(
                        "Authorization",
                        "Bearer " + tokenValido("42")
                    )
            )
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.codigo")
                .value("SOLICITUD_INVALIDA"));
    }
}