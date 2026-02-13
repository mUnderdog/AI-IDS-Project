# 🚀 Quick Launch Scripts for AI IDS

## One-Click Deployment Scripts

### start_ids_demo.ps1
# Quick launcher for IDS with Cloudflare Tunnel

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  AI IDS - Quick Demo Launcher                 " -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

$PROJECT_DIR = "D:\Disk D\Study Material\AI & ML\AI_IDS Project"

# Navigate to project directory
cd $PROJECT_DIR

Write-Host "[1/3] Starting AI IDS..." -ForegroundColor Yellow
Write-Host ""

# Start IDS in background
$IDS_JOB = Start-Job -ScriptBlock {
    param($dir)
    cd $dir
    python run_ids.py
} -ArgumentList $PROJECT_DIR

# Wait for IDS to initialize
Write-Host "Waiting for IDS to start (10 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host ""
Write-Host "[2/3] Verifying local dashboard..." -ForegroundColor Yellow

# Check if localhost:8501 is responding
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8501" -TimeoutSec 5 -UseBasicParsing
    Write-Host "[✓] Local dashboard is ready!" -ForegroundColor Green
}
catch {
    Write-Host "[!] Warning: Dashboard may still be starting..." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "[3/3] Creating Cloudflare Tunnel..." -ForegroundColor Yellow
Write-Host ""

# Check if cloudflared exists
if (-Not (Test-Path ".\cloudflared.exe")) {
    Write-Host "[!] Cloudflared not found. Downloading..." -ForegroundColor Yellow
    Invoke-WebRequest -Uri "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" -OutFile cloudflared.exe
    Write-Host "[✓] Cloudflared downloaded!" -ForegroundColor Green
    Write-Host ""
}

# Start tunnel
Write-Host "Starting tunnel (this will show your public URL)..." -ForegroundColor Cyan
Write-Host ""
Write-Host "================================================" -ForegroundColor Green
Write-Host "  SETUP COMPLETE - IDS IS LIVE!                " -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Local URL:  http://localhost:8501" -ForegroundColor White
Write-Host ""
Write-Host "Public URL will appear below:" -ForegroundColor White
Write-Host "Look for: https://....trycloudflare.com" -ForegroundColor Yellow
Write-Host ""
Write-Host "To stop: Press Ctrl+C (will ask to clean up)" -ForegroundColor Cyan
Write-Host ""

# Start tunnel (foreground - will show URL)
.\cloudflared.exe tunnel --url http://localhost:8501

# Cleanup when tunnel is stopped
Write-Host ""
Write-Host "Stopping IDS..." -ForegroundColor Yellow
Stop-Job -Job $IDS_JOB
Remove-Job -Job $IDS_JOB
Write-Host "[✓] Cleanup complete!" -ForegroundColor Green
