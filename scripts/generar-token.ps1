# Generador de JWT exclusivo para el entorno experimental CLAB.

param(
    [ValidateRange(1, 2147483647)]
    [long]$IdUsuario = 42,

    [ValidateRange(1, 1440)]
    [int]$Minutos = 120,

    [string]$EnvFile = (
        Join-Path $PSScriptRoot "../.env"
    )
)

$ErrorActionPreference = "Stop"

function ConvertTo-Base64Url {
    param([byte[]]$Bytes)

    return [Convert]::ToBase64String($Bytes).
        TrimEnd('=').
        Replace('+', '-').
        Replace('/', '_')
}

if (-not (Test-Path -LiteralPath $EnvFile)) {
    throw "No existe el archivo .env. Configure el entorno local."
}

$linea = Get-Content -LiteralPath $EnvFile |
    Where-Object {
        $_ -match '^\s*CLAB_JWT_SECRET_BASE64\s*='
    } |
    Select-Object -Last 1

if (-not $linea) {
    throw "CLAB_JWT_SECRET_BASE64 no esta definido."
}

$secreto = ($linea -split '=', 2)[1].
    Trim().
    Trim('"').
    Trim("'")

try {
    $clave = [Convert]::FromBase64String($secreto)
}
catch {
    throw "El secreto JWT no tiene un formato Base64 valido."
}

if ($clave.Length -lt 32) {
    throw "El secreto debe contener al menos 32 bytes."
}

$ahora = [DateTimeOffset]::UtcNow

$header = @{
    alg = "HS256"
    typ = "JWT"
} | ConvertTo-Json -Compress

$payload = @{
    sub = $IdUsuario.ToString()
    iss = "clab-identidad-lab"
    aud = "clab-reservas"
    iat = $ahora.ToUnixTimeSeconds()
    exp = $ahora.AddMinutes($Minutos).ToUnixTimeSeconds()
} | ConvertTo-Json -Compress

$header64 = ConvertTo-Base64Url `
    ([Text.Encoding]::UTF8.GetBytes($header))

$payload64 = ConvertTo-Base64Url `
    ([Text.Encoding]::UTF8.GetBytes($payload))

$contenido = "$header64.$payload64"

$hmac = [System.Security.Cryptography.HMACSHA256]::new(
    $clave
)

try {
    $firma = $hmac.ComputeHash(
        [Text.Encoding]::UTF8.GetBytes($contenido)
    )

    $firma64 = ConvertTo-Base64Url $firma

    Write-Output "$contenido.$firma64"
}
finally {
    $hmac.Dispose()
}