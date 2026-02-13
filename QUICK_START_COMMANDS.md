# 🎯 Quick Start Commands - Cheat Sheet

## One-Click Demo Launcher

### Windows (PowerShell as Administrator)
```powershell
cd "D:\Disk D\Study Material\AI & ML\AI_IDS Project"
.\start_ids_demo.ps1
```

This single script will:
1. ✅ Start the IDS
2. ✅ Wait for it to initialize
3. ✅ Create Cloudflare Tunnel
4. ✅ Display public URL
5. ✅ Auto-cleanup when you stop (Ctrl+C)

---

## Manual Control (If you prefer step-by-step)

### Step 1: Start IDS
```powershell
# PowerShell as Administrator
cd "D:\Disk D\Study Material\AI & ML\AI_IDS Project"
python run_ids.py
```

### Step 2: Create Tunnel (NEW PowerShell window)
```powershell
cd "D:\Disk D\Study Material\AI & ML\AI_IDS Project"
.\cloudflared.exe tunnel --url http://localhost:8501
```

### Step 3: Copy Public URL
Look for: `https://....trycloudflare.com`

### Step 4: Stop Everything
- Tunnel: Ctrl+C in cloudflared window
- IDS: Ctrl+C in run_ids.py window

---

## Saved URLs (From This Session)

**Current Public URL** (valid while tunnel is running):
```
https://naples-venue-gentle-adjustments.trycloudflare.com
```

**Local URLs** (always the same):
```
http://localhost:8501
http://10.57.12.25:8501 (network access)
```

---

## Quick Commands Reference

### Check if IDS is Running
```powershell
Get-Process python
netstat -ano | findstr :8501
```

### Check if Tunnel is Running
```powershell
Get-Process cloudflared
```

### Generate Test Traffic
```powershell
# Basic traffic
ping google.com -n 20
curl http://example.com

# HTTPS traffic
curl https://github.com
curl https://www.google.com

# Multiple requests
1..10 | ForEach-Object { curl http://example.com }
```

### Stop All Components
```powershell
# Stop IDS
Get-Process python | Stop-Process

# Stop Tunnel
Get-Process cloudflared | Stop-Process
```

---

## Environment Variables (Optional Customization)

Create `.env` file:
```bash
NETWORK_INTERFACE=Wi-Fi
STREAMLIT_PORT=8501
OLLAMA_ENABLED=true
FLOW_TIMEOUT=2.0
```

Then use:
```powershell
# Load environment and run
Get-Content .env | ForEach-Object {
    if ($_ -match '=') {
        $var = $_.Split('=')
        [Environment]::SetEnvironmentVariable($var[0], $var[1])
    }
}
python run_ids.py
```

---

## Bookmarks for Quick Access

### Documentation
- **Main README**: [README.md](README.md)
- **Quick Start**: [QUICKSTART.md](QUICKSTART.md)
- **Full Deployment**: [README_DEPLOYMENT.md](README_DEPLOYMENT.md)
- **Remote Access**: [REMOTE_ACCESS.md](REMOTE_ACCESS.md)
- **Demo Guide**: [DEMO_GUIDE.md](DEMO_GUIDE.md) ⭐ NEW!

### URLs (Save these!)
```
📍 Local Dashboard:  http://localhost:8501
📍 Network Access:   http://10.57.12.25:8501
🌍 Public URL:       https://naples-venue-gentle-adjustments.trycloudflare.com
                    (changes each time you start tunnel)
```

---

## Keyboard Shortcuts

While in PowerShell:
- `Ctrl+C` - Stop current process
- `Ctrl+Break` - Force terminate
- `Up Arrow` - Previous command
- `Tab` - Autocomplete

---

## Troubleshooting Quick Fixes

### Dashboard won't load
```powershell
# Restart IDS
Get-Process python | Stop-Process
python run_ids.py
```

### Public URL not working
```powershell
# Restart tunnel
Get-Process cloudflared | Stop-Process
.\cloudflared.exe tunnel --url http://localhost:8501
```

### Port 8501 in use
```powershell
# Find what's using it
netstat -ano | findstr :8501

# Kill that process
Stop-Process -Id <PID>
```

---

## Pre-Demo Checklist

5 minutes before your demo:

- [ ] Run `.\start_ids_demo.ps1`
- [ ] Wait for public URL to appear
- [ ] Copy URL to clipboard
- [ ] Test URL in browser
- [ ] Generate some test traffic
- [ ] Verify logs are appearing
- [ ] Keep PowerShell windows open
- [ ] You're ready! 🚀

---

## Post-Demo

After your demo:
- [ ] Press Ctrl+C in tunnel window
- [ ] Press Ctrl+C in IDS window
- [ ] Or just run: `Get-Process python,cloudflared | Stop-Process`

---

**Save this file for quick reference!**

## File Location
```
D:\Disk D\Study Material\AI & ML\AI_IDS Project\QUICK_START_COMMANDS.md
```
