# 🚀 AI IDS - Quick Start Deployment Guide

Get your AI-Powered Intrusion Detection System running in **under 5 minutes**!

## 🎯 Choose Your Deployment Path

### 🪟 Windows Users

```powershell
# 1. Install Docker Desktop from https://www.docker.com/products/docker-desktop
# 2. Open PowerShell as Administrator
# 3. Navigate to this directory
cd "D:\Disk D\Study Material\AI & ML\AI_IDS Project"

# 4. Run deployment script
.\deploy_local.ps1

# 5. Access dashboard
# Browser will auto-open to http://localhost:8501
```

### 🐧 Linux Users

```bash
# 1. Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# Log out and log back in

# 2. Navigate to project directory
cd /path/to/AI_IDS_Project

# 3. Make script executable
chmod +x deploy_local.sh

# 4. Run deployment script
sudo bash deploy_local.sh

# 5. Access dashboard at http://localhost:8501
```

---

## 🌐 Remote Access (For Demos)

Want to share your dashboard with others? Set up a public URL in 1 minute:

### Cloudflare Tunnel (Recommended - Free & Unlimited)

```bash
# Download cloudflared
# Windows:
Invoke-WebRequest -Uri "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" -OutFile cloudflared.exe

# Linux:
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64
chmod +x cloudflared-linux-amd64

# Start tunnel (make sure IDS is running first)
cloudflared tunnel --url http://localhost:8501

# You'll get a public URL like: https://random-name.trycloudflare.com
# Share this URL with anyone!
```

### ngrok (Alternative)

```bash
# Download from https://ngrok.com/download
ngrok http 8501

# You'll get a URL like: https://abc123.ngrok.io
```

---

## ☁️ Cloud Deployment (Free Tier)

### AWS EC2 Free Tier

```bash
# 1. Launch t2.micro Ubuntu instance
# 2. Allow inbound TCP 8501 in security group
# 3. SSH into instance

ssh -i your-key.pem ubuntu@your-ec2-ip

# 4. Install Docker
curl -fsSL https://get.docker.com | sh

# 5. Upload project files (or clone from git)
# 6. Run deployment
sudo bash deploy_local.sh

# 7. Access at http://your-ec2-ip:8501
```

---

## 📖 Full Documentation

- **[README_DEPLOYMENT.md](README_DEPLOYMENT.md)** - Complete deployment guide with troubleshooting
- **[REMOTE_ACCESS.md](REMOTE_ACCESS.md)** - Detailed remote access setup

---

## ⚙️ Configuration

Default settings work out of the box! To customize:

```bash
# Copy environment template
cp .env.example .env

# Edit .env file
# Change network interface, ports, etc.
# Then deploy with:
docker-compose up -d
```

---

## 🔧 Common Commands

```bash
# View container logs
docker logs -f ai-ids-system

# Stop container
docker stop ai-ids-system

# Restart container
docker restart ai-ids-system

# Remove container
docker rm -f ai-ids-system

# Rebuild image
docker build -t ai-ids:latest .
```

---

## ❓ Troubleshooting

**Dashboard not accessible?**
- Wait 10-15 seconds after starting container
- Check logs: `docker logs ai-ids-system`
- Verify Docker is running: `docker ps`

**No network traffic captured?**
- Ensure correct network interface is selected
- Generate some traffic (browse websites, ping servers)
- Check container has privileged access

**Port 8501 already in use?**
```bash
# Use different port
docker run -d --name ai-ids-system -p 8502:8501 ...
# Access at http://localhost:8502
```

**More help?** See [README_DEPLOYMENT.md](README_DEPLOYMENT.md) troubleshooting section.

---

## 🎨 System Architecture

```
┌─────────────────────────────────────┐
│   Docker Container (ai-ids)         │
│                                     │
│  ┌──────────────┐  ┌─────────────┐ │
│  │   Packet     │  │  Streamlit  │ │
│  │   Sniffer    │─▶│  Dashboard  │ │
│  │  (PyShark)   │  │   (8501)    │ │
│  └──────────────┘  └─────────────┘ │
│         │                          │
│         ▼                          │
│  ┌──────────────┐                 │
│  │ Random Forest│                 │
│  │   Classifier │                 │
│  └──────────────┘                 │
└─────────────────────────────────────┘
         │
         ▼
  Network Traffic
```

---

## ✨ Features

- 🔍 **Real-time Packet Capture** with PyShark
- 🤖 **ML-based Detection** using Random Forest
- 🎨 **Retro Terminal UI** with custom dashboard
- 📊 **Live Metrics** and flow analysis
- 🧠 **AI Explanations** (optional Ollama integration)
- 🐳 **Docker Containerized** for easy deployment

---

## 🔒 Security Note

> **Important**: This container runs in privileged mode for packet capture. 
> Only run on trusted networks. For production use, implement authentication 
> and use HTTPS.

---

## 📝 Project Files

**Deployment**:
- `Dockerfile` - Container configuration
- `docker-compose.yml` - Orchestration
- `deploy_local.ps1` - Windows deployment
- `deploy_local.sh` - Linux deployment

**Application**:
- `run_ids.py` - Main orchestrator
- `packet_sniffer/sniffer_01.py` - Packet capture
- `app.py` - Streamlit dashboard
- `rf_cicids_binary.joblib` - ML model

---

## 🎓 Need Help?

1. Check [README_DEPLOYMENT.md](README_DEPLOYMENT.md) for comprehensive guide
2. Check [REMOTE_ACCESS.md](REMOTE_ACCESS.md) for tunneling setup
3. Review container logs: `docker logs ai-ids-system`
4. Verify Docker installation: `docker --version`

---

**Ready to deploy?** Choose your platform above and get started! 🚀
