package com.clab.reservas.security;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import org.springframework.security.oauth2.core.DelegatingOAuth2TokenValidator;
import org.springframework.security.oauth2.core.OAuth2Error;
import org.springframework.security.oauth2.core.OAuth2TokenValidator;
import org.springframework.security.oauth2.core.OAuth2TokenValidatorResult;

import org.springframework.security.oauth2.jose.jws.MacAlgorithm;

import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtValidators;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;

import javax.crypto.spec.SecretKeySpec;

import java.util.Base64;

@Configuration
public class JwtConfig {

    private static final String EMISOR =
        "clab-identidad-lab";

    private static final String AUDIENCIA =
        "clab-reservas";

    @Bean
    public JwtDecoder jwtDecoder(
            @Value("${clab.jwt.secret-base64}")
            String secretoBase64) {

        byte[] clave;

        try {
            clave = Base64.getDecoder()
                .decode(secretoBase64);

        } catch (IllegalArgumentException ex) {
            throw new IllegalStateException(
                "El secreto JWT debe estar codificado en Base64."
            );
        }

        if (clave.length < 32) {
            throw new IllegalStateException(
                "El secreto JWT debe contener al menos 32 bytes."
            );
        }

        SecretKeySpec claveSecreta =
            new SecretKeySpec(clave, "HmacSHA256");

        NimbusJwtDecoder decoder =
            NimbusJwtDecoder
                .withSecretKey(claveSecreta)
                .macAlgorithm(MacAlgorithm.HS256)
                .build();

        OAuth2TokenValidator<Jwt> validacionesBase =
            JwtValidators.createDefaultWithIssuer(EMISOR);

        OAuth2TokenValidator<Jwt> validarAudiencia =
            jwt -> {

                if (jwt.getAudience() != null
                        && jwt.getAudience()
                            .contains(AUDIENCIA)) {

                    return OAuth2TokenValidatorResult
                        .success();
                }

                return tokenInvalido(
                    "La audiencia del token no es valida."
                );
            };

        OAuth2TokenValidator<Jwt> validarExpiracion =
            jwt -> {

                if (jwt.getExpiresAt() == null) {
                    return tokenInvalido(
                        "El token debe tener fecha de expiracion."
                    );
                }

                return OAuth2TokenValidatorResult
                    .success();
            };

        OAuth2TokenValidator<Jwt> validarUsuario =
            jwt -> {

                try {
                    if (Long.parseLong(jwt.getSubject()) > 0) {

                        return OAuth2TokenValidatorResult
                            .success();
                    }

                } catch (NumberFormatException ex) {
                    return tokenInvalido(
                        "El identificador de usuario no es valido."
                    );
                }

                return tokenInvalido(
                    "El identificador de usuario no es valido."
                );
            };

        decoder.setJwtValidator(
            new DelegatingOAuth2TokenValidator<>(
                validacionesBase,
                validarAudiencia,
                validarExpiracion,
                validarUsuario
            )
        );

        return decoder;
    }

    private static OAuth2TokenValidatorResult tokenInvalido(
            String mensaje) {

        return OAuth2TokenValidatorResult.failure(
            new OAuth2Error(
                "invalid_token",
                mensaje,
                null
            )
        );
    }
}