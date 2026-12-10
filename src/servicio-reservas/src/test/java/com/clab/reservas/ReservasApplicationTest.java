package com.clab.reservas;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
class ReservasApplicationTest {

    @Autowired
    private MockMvc mockMvc;

    @Test
    void contextLoads() {
    }

    @Test
    void healthDisponibleSinAutenticacion() throws Exception {

        mockMvc.perform(get("/health"))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.status").value("UP"));
    }

    @Test
    void rutasProtegidasSinAutenticacion() throws Exception {

        mockMvc.perform(get("/api/v1/reservas"))

            .andExpect(status().isUnauthorized())

            .andExpect(header().string(
                "WWW-Authenticate",
                "Bearer"
            ))

            .andExpect(jsonPath("$.codigo")
                .value("NO_AUTENTICADO"))

            .andExpect(jsonPath("$.mensaje").isNotEmpty())

            .andExpect(jsonPath("$.correlacionId")
                .isNotEmpty());
    }
}