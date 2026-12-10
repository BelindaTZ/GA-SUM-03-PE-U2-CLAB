package com.clab.reservas;

import com.clab.reservas.dto.ErrorResponse;
import com.fasterxml.jackson.databind.ObjectMapper;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;

import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.config.http.SessionCreationPolicy;

import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.AuthenticationEntryPoint;
import org.springframework.security.web.access.AccessDeniedHandler;

@Configuration
public class SecurityConfig {

    @Bean
    public SecurityFilterChain securityFilterChain(
            HttpSecurity http,
            ObjectMapper objectMapper) throws Exception {

        AuthenticationEntryPoint noAutenticado =
            (request, response, exception) -> {

                response.setStatus(401);
                response.setContentType(
                    MediaType.APPLICATION_JSON_VALUE
                );
                response.setCharacterEncoding("UTF-8");
                response.setHeader(
                    HttpHeaders.WWW_AUTHENTICATE,
                    "Bearer"
                );

                objectMapper.writeValue(
                    response.getOutputStream(),
                    ErrorResponse.crear(
                        "NO_AUTENTICADO",
                        "Se requiere un token de sesion valido."
                    )
                );
            };

        AccessDeniedHandler accesoDenegado =
            (request, response, exception) -> {

                response.setStatus(403);
                response.setContentType(
                    MediaType.APPLICATION_JSON_VALUE
                );
                response.setCharacterEncoding("UTF-8");

                objectMapper.writeValue(
                    response.getOutputStream(),
                    ErrorResponse.crear(
                        "ACCESO_DENEGADO",
                        "No tiene permiso para realizar esta operacion."
                    )
                );
            };

        http
            .csrf(AbstractHttpConfigurer::disable)
            .formLogin(AbstractHttpConfigurer::disable)
            .httpBasic(AbstractHttpConfigurer::disable)

            .sessionManagement(session -> session
                .sessionCreationPolicy(
                    SessionCreationPolicy.STATELESS
                )
            )

            .authorizeHttpRequests(auth -> auth

                .requestMatchers(
                    HttpMethod.GET,
                    "/health"
                ).permitAll()

                .requestMatchers(
                    HttpMethod.POST,
                    "/api/v1/reservas"
                ).authenticated()

                .requestMatchers(
                    HttpMethod.GET,
                    "/api/v1/reservas",
                    "/api/v1/reservas/{id}"
                ).authenticated()

                .requestMatchers(
                    HttpMethod.PATCH,
                    "/api/v1/reservas/{id}"
                ).authenticated()

                .anyRequest().denyAll()
            )

            .exceptionHandling(errors -> errors
                .authenticationEntryPoint(noAutenticado)
                .accessDeniedHandler(accesoDenegado)
            )

            .oauth2ResourceServer(oauth2 -> oauth2
                .jwt(jwt -> {})
                .authenticationEntryPoint(noAutenticado)
                .accessDeniedHandler(accesoDenegado)
            );

        return http.build();
    }
}