# AI IDS - Windows Deployment Script
# Run this script with PowerShell as Administrator

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  AI Intrusion Detection System - Deployment   " -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
Write-Host "[*] Checking Docker installation..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version
    Write-Host "[+] Docker found: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "[!] ERROR: Docker is not installed or not in PATH" -ForegroundColor Red
    Write-Host "    Please install Docker Desktop from: https://www.docker.com/products/docker-desktop" -ForegroundColor Red
    exit 1
}

# Check if Docker is running
Write-Host "[*] Checking if Docker is running..." -ForegroundColor Yellow
try {
    docker ps | Out-Null
    Write-Host "[+] Docker daemon is running" -ForegroundColor Green
} catch {
    Write-Host "[!] ERROR: Docker daemon is not running" -ForegroundColor Red
    Write-Host "    Please start Docker Desktop" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  Deployment Options                            " -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "1. Quick Start (default settings)"
Write-Host "2. Custom Configuration (.env file)"
Write-Host "3. Docker Compose (with volumes)"
Write-Host ""

$choice = Read-Host "Select deployment option (1-3)"

if ($choice -eq "2") {
    Write-Host ""
    Write-Host "[*] Checking for .env file..." -ForegroundColor Yellow
    if (-Not (Test-Path ".env")) {
        Write-Host "[!] .env file not found. Creating from template..." -ForegroundColor Yellow
        Copy-Item ".env.example" ".env"
        Write-Host "[+] Created .env file. Please edit it and run this script again." -ForegroundColor Green
        exit 0
    }
    Write-Host "[+] Using configuration from .env file" -ForegroundColor Green
}

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  Building Docker Image                         " -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan

Write-Host "[*] Building Docker image (this may take a few minutes)..." -ForegroundColor Yellow
docker build -t ai-ids:latest .

if ($LASTEXITCODE -ne 0) {
    Write-Host "[!] ERROR: Docker build failed" -ForegroundColor Red
    exit 1
}

Write-Host "[+] Docker image built successfully" -ForegroundColor Green

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  Starting AI IDS Container                     " -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan

if ($choice -eq "3") {
    Write-Host "[*] Starting with Docker Compose..." -ForegroundColor Yellow
    docker-compose up -d
} else {
    # Get network interface
    Write-Host ""
    Write-Host "[*] Detecting network interfaces..." -ForegroundColor Yellow
    $interfaces = Get-NetAdapter | Where-Object {$_.Status -eq "Up"} | Select-Object -ExpandProperty Name
    
    Write-Host "Available network interfaces:" -ForegroundColor Cyan
    for ($i=0; $i -lt $interfaces.Count; $i++) {
        Write-Host "  $($i+1). $($interfaces[$i])"
    }
    
    $interfaceChoice = Read-Host "Select interface number (or press Enter for default: Wi-Fi)"
    
    if ($interfaceChoice) {
        $selectedInterface = $interfaces[[int]$interfaceChoice - 1]
    } else {
        $selectedInterface = "Wi-Fi"
    }
    
    Write-Host "[*] Using network interface: $selectedInterface" -ForegroundColor Yellow
    Write-Host "[*] Starting container..." -ForegroundColor Yellow
    
    # Stop and remove existing container if it exists
    docker stop ai-ids-system 2>$null
    docker rm ai-ids-system 2>$null
    
    docker run -d `
        --name ai-ids-system `
        --privileged `
        --network host `
        -e NETWORK_INTERFACE="$selectedInterface" `
        -e STREAMLIT_PORT=8501 `
        -v "${PWD}:/app/data" `
        ai-ids:latest
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "[!] ERROR: Failed to start container" -ForegroundColor Red
    exit 1
}

Write-Host "[+] AI IDS is now running!" -ForegroundColor Green
Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  Access Information                            " -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "Dashboard URL: http://localhost:8501" -ForegroundColor Green
Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Cyan
Write-Host "  View logs:     docker logs -f ai-ids-system" -ForegroundColor White
Write-Host "  Stop system:   docker stop ai-ids-system" -ForegroundColor White
Write-Host "  Restart:       docker restart ai-ids-system" -ForegroundColor White
Write-Host "  Remove:        docker rm -f ai-ids-system" -ForegroundColor White
Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan

# Wait a few seconds and try to open browser
Start-Sleep -Seconds 5
Write-Host "[*] Opening dashboard in browser..." -ForegroundColor Yellow
Start-Process "http://localhost:8501"

Write-Host ""
Write-Host "[+] Deployment complete!" -ForegroundColor Green
