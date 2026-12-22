# Sobe o TeVejo completo com um comando (chamado por scripts\rodar.cmd).
#   .\scripts\rodar.cmd          sobe banco, backend e frontend
#   .\scripts\rodar.cmd demo     sobe e carrega os dados de demonstracao
#   .\scripts\rodar.cmd parar    para tudo (os dados do banco sao mantidos)
param([string]$Acao = 'subir')

if ($Acao -notin 'subir', 'demo', 'parar') {
    Write-Host 'Uso: .\scripts\rodar.cmd [demo|parar]'
    exit 1
}

$raiz = Split-Path -Parent $PSScriptRoot
Set-Location $raiz

function Test-Docker {
    cmd /c "docker info >nul 2>nul"
    return $LASTEXITCODE -eq 0
}

function New-Segredo {
    $bytes = New-Object byte[] 32
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    $rng.GetBytes($bytes)
    $rng.Dispose()
    return -join ($bytes | ForEach-Object { $_.ToString('x2') })
}

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host 'Docker nao encontrado. Instale o Docker Desktop: https://www.docker.com/products/docker-desktop/'
    exit 1
}
if (-not (Test-Docker)) {
    Write-Host 'O Docker nao esta respondendo. Abra o Docker Desktop, espere ele iniciar e rode de novo.'
    exit 1
}

if ($Acao -eq 'parar') {
    docker compose down
    exit $LASTEXITCODE
}

# Primeira vez: cria o .env com chave e senha aleatorias. Um .env existente nunca e alterado.
$arquivoEnv = Join-Path $raiz '.env'
if (-not (Test-Path $arquivoEnv)) {
    $utf8 = New-Object Text.UTF8Encoding($false)
    $texto = [IO.File]::ReadAllText((Join-Path $raiz '.env.example'), $utf8)
    $texto = $texto -replace '(?m)^DJANGO_SECRET_KEY=[^\r\n]*', "DJANGO_SECRET_KEY=$(New-Segredo)"
    $texto = $texto -replace '(?m)^POSTGRES_PASSWORD=[^\r\n]*', "POSTGRES_PASSWORD=$(New-Segredo)"
    [IO.File]::WriteAllText($arquivoEnv, $texto, $utf8)
    Write-Host 'Arquivo .env criado com chave e senha aleatorias.'
}

docker compose up -d --build --wait
if ($LASTEXITCODE -ne 0) {
    Write-Host 'A aplicacao nao subiu. Veja o motivo com: docker compose logs'
    exit 1
}

if ($Acao -eq 'demo') {
    docker compose exec -T -u app backend python manage.py popular_banco --confirm-production
    if ($LASTEXITCODE -ne 0) { exit 1 }
}

Write-Host ''
Write-Host 'TeVejo no ar: https://localhost'
Write-Host 'O certificado e local: no aviso do navegador, clique em Avancado e continue.'
Write-Host 'Para parar: .\scripts\rodar.cmd parar'
