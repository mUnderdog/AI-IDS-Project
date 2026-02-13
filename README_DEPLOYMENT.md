# AI IDS Deployment Guide

A comprehensive guide for deploying the AI-Powered Intrusion Detection System across different platforms and scenarios.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Local Deployment](#local-deployment)
- [Cloud Deployment](#cloud-deployment)
- [Remote Access](#remote-access)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Architecture](#architecture)

---

## Prerequisites

### Required Software

**Docker Desktop** (Windows/Mac) or **Docker Engine** (Linux)

#### Windows Installation
1. Download [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop)
2. Run the installer
3. Restart your computer
4. Verify installation: `docker --version`

#### Linux Installation
```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# Log out and log back in

# Verify installation
docker --version
```

### System Requirements

- **OS**: Windows 10/11 (64-bit) or Linux (kernel 3.10+)
- **RAM**: Minimum 4GB (8GB recommended)
- **Disk**: 5GB free space
- **Network**: Active network interface for packet capture

---

## Quick Start

### Windows (PowerShell as Administrator)

```powershell
# Navigate to project directory
cd "D:\Disk D\Study Material\AI & ML\AI_IDS Project"

# Run deployment script
.\deploy_local.ps1
```

### Linux (with sudo)

```bash
# Navigate to project directory
cd "/path/to/AI_IDS Project"

# Make script executable
chmod +x deploy_local.sh

# Run deployment script
sudo bash deploy_local.sh
```

The deployment script will:
1. ✅ Check Docker installation
2. ✅ Build the Docker image
3. ✅ Detect network interfaces
4. ✅ Start the IDS container
5. ✅ Open dashboard in browser

**Access the dashboard**: [http://localhost:8501](http://localhost:8501)

---

## Local Deployment

### Option 1: Automated Deployment (Recommended)

Use the deployment scripts as shown in Quick Start above.

### Option 2: Manual Docker Build

```bash
# Build Docker image
docker build -t ai-ids:latest .

# Run container (replace Wi-Fi with your network interface)
docker run -d \
  --name ai-ids-system \
  --privileged \
  --network host \
  -e NETWORK_INTERFACE="Wi-Fi" \
  -v "$(pwd):/app/data" \
  ai-ids:latest
```

### Option 3: Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Finding Your Network Interface

**Windows**:
```powershell
Get-NetAdapter | Where-Object {$_.Status -eq "Up"} | Select-Object Name
```

Common names: `Wi-Fi`, `Ethernet`, `Local Area Connection`

**Linux**:
```bash
ip link show
# or
ifconfig
```

Common names: `eth0`, `wlan0`, `enp0s3`, `any` (captures all)

---

## Cloud Deployment

Deploy on cloud platforms using free tiers for demos and testing.

### AWS EC2 Free Tier

**1. Launch EC2 Instance**
- AMI: Ubuntu Server 22.04 LTS
- Instance Type: t2.micro (free tier)
- Security Group: Allow inbound TCP 8501

**2. Connect and Deploy**
```bash
# SSH into instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker ubuntu

# Clone/upload your project
# Then run deployment script
sudo bash deploy_local.sh
```

**3. Access Dashboard**
```
http://your-ec2-ip:8501
```

### Google Cloud Platform (GCP)

**1. Create Compute Engine VM**
- Machine type: e2-micro (free tier)
- Boot disk: Ubuntu 22.04 LTS
- Firewall: Allow HTTP traffic on 8501

**2. Deploy**
```bash
# SSH via browser or gcloud CLI
gcloud compute ssh your-instance

# Install Docker & deploy (same as AWS)
```

### Azure Free Services

**1. Create Virtual Machine**
- Size: B1s (free tier)
- Image: Ubuntu 22.04
- Network: Allow port 8501

**2. Deploy** (same steps as AWS/GCP)

> [!IMPORTANT]
> **Security Note**: For production, use HTTPS with proper authentication. For demos, restrict access via IP whitelisting in security groups.

---

## Remote Access

For accessing your IDS from anywhere (perfect for demos).

### Cloudflare Tunnel (Recommended - Free, No Account Required)

```bash
# Install cloudflared
# Windows (PowerShell as Admin)
Invoke-WebRequest -Uri "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" -OutFile cloudflared.exe

# Linux
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64
chmod +x cloudflared-linux-amd64

# Start tunnel
./cloudflared tunnel --url http://localhost:8501
```

You'll get a public URL like: `https://random-name.trycloudflare.com`

### ngrok (Free Tier)

```bash
# Download from https://ngrok.com/download
# No account needed for basic use

# Start tunnel
ngrok http 8501
```

Public URL: `https://random-id.ngrok.io`

See [REMOTE_ACCESS.md](REMOTE_ACCESS.md) for detailed remote access setup.

---

## Configuration

### Environment Variables

Create a `.env` file from the template:

```bash
cp .env.example .env
```

**Available Options**:

| Variable | Default | Description |
|----------|---------|-------------|
| `NETWORK_INTERFACE` | `Wi-Fi` | Network interface to monitor |
| `STREAMLIT_PORT` | `8501` | Web dashboard port |
| `OLLAMA_ENABLED` | `true` | Enable AI explanations |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama API endpoint |
| `OLLAMA_MODEL` | `llama3.2:3b` | Ollama model to use |
| `FLOW_TIMEOUT` | `2.0` | Flow timeout in seconds |

### Custom Configuration Example

```env
NETWORK_INTERFACE=eth0
STREAMLIT_PORT=8080
OLLAMA_ENABLED=false
```

Then deploy:
```bash
docker-compose up -d
```

---

## Troubleshooting

### Docker Build Fails

**Issue**: `failed to fetch metadata`

**Solution**:
```bash
# Clear Docker cache
docker builder prune -a

# Rebuild
docker build --no-cache -t ai-ids:latest .
```

### Permission Denied (Linux)

**Issue**: `permission denied while trying to connect to the Docker daemon`

**Solution**:
```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Log out and log back in
# Or run with sudo
sudo docker-compose up -d
```

### No Network Traffic Captured

**Issue**: Dashboard shows no logs

**Solutions**:
1. **Check interface name**: Verify `NETWORK_INTERFACE` matches your actual interface
2. **Generate traffic**: Browse websites, ping servers to generate traffic
3. **Check container logs**:
   ```bash
   docker logs ai-ids-system
   ```

### Container Crashes on Start

**Issue**: Container exits immediately

**Solution**:
```bash
# View detailed logs
docker logs ai-ids-system

# Common fixes:
# 1. Ensure model file exists: rf_cicids_binary.joblib
# 2. Check file permissions
# 3. Verify network interface exists
```

### Port 8501 Already in Use

**Issue**: `port is already allocated`

**Solution**:
```bash
# Option 1: Stop conflicting container
docker stop $(docker ps -q --filter "expose=8501")

# Option 2: Use different port
docker run -d \
  --name ai-ids-system \
  -p 8502:8501 \
  ...other options...
  ai-ids:latest
```

### Ollama Not Working

**Issue**: AI explanations show "Ollama unavailable"

**Solutions**:
1. **Disable Ollama** (if not needed):
   ```bash
   docker run ... -e OLLAMA_ENABLED=false ...
   ```

2. **Install Ollama** (optional):
   ```bash
   # Linux/Mac
   curl https://ollama.ai/install.sh | sh
   ollama run llama3.2:3b
   ```

---

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────┐
│                 AI IDS System                       │
│                                                     │
│  ┌──────────────┐         ┌──────────────┐        │
│  │   Packet     │  flows  │   Streamlit  │        │
│  │   Sniffer    │────────▶│   Dashboard  │        │
│  │ (PyShark)    │   CSV   │    (Web UI)  │        │
│  └──────────────┘         └──────────────┘        │
│         │                         │                │
│         │                         │                │
│         ▼                         ▼                │
│  ┌──────────────┐         ┌──────────────┐        │
│  │  Random      │         │    Ollama    │        │
│  │  Forest      │         │  (Optional)  │        │
│  │  Classifier  │         │              │        │
│  └──────────────┘         └──────────────┘        │
│                                                     │
│  Data Storage: CSV files (flows_for_model.csv,     │
│                all_logs.csv, new_logs.csv)         │
└─────────────────────────────────────────────────────┘
                         │
                         ▼
              Network Traffic (Captured)
```

### Data Flow

1. **Packet Capture**: `sniffer_01.py` captures live network packets
2. **Flow Aggregation**: Packets grouped into flows (5-tuple)
3. **Feature Extraction**: Statistical features computed per flow
4. **ML Prediction**: Random Forest classifies flow as Benign/Attack
5. **Logging**: Results written to CSV files
6. **Visualization**: Dashboard displays real-time alerts and analysis

### Docker Architecture

```
┌────────────────────────────────────────┐
│        Host Machine                    │
│                                        │
│  ┌──────────────────────────────────┐ │
│  │  Docker Container (ai-ids)       │ │
│  │  ┌────────────────────────────┐  │ │
│  │  │  Python 3.11               │  │ │
│  │  │  - Streamlit               │  │ │
│  │  │  - PyShark                 │  │ │
│  │  │  - scikit-learn            │  │ │
│  │  └────────────────────────────┘  │ │
│  │                                  │ │
│  │  Network: host (privileged)      │ │
│  │  Volumes: ./logs, ./data         │ │
│  └──────────────────────────────────┘ │
│            │                           │
│            ▼                           │
│     Network Interface                 │
│     (eth0, Wi-Fi, etc.)               │
└────────────────────────────────────────┘
```

---

## Advanced Topics

### Running Without Docker

If you prefer to run natively:

```bash
# Install dependencies
pip install -r requirements.txt

# Install tshark/tcpdump
# Windows: Install Wireshark (includes tshark)
# Linux: sudo apt-get install tshark tcpdump

# Run directly (requires admin/root)
python run_ids.py
```

### Persistent Data

Logs are stored in CSV files which persist across container restarts via volume mounts:
- `flows_for_model.csv` - Live capture buffer
- `all_logs.csv` - Historical logs
- `new_logs.csv` - Logs since last refresh
- `log_state.txt` - State tracking

### Security Considerations

> [!CAUTION]
> **Privileged Mode**: This container runs in privileged mode for packet capture. Only run on trusted networks.

**Best Practices**:
- Don't expose port 8501 to public internet without authentication
- Use Cloudflare Tunnel or VPN for remote access
- Run on isolated network segments for testing
- Monitor resource usage to prevent DoS

---

## Support & Resources

- **GitHub Issues**: Report bugs and request features
- **Documentation**: See `REMOTE_ACCESS.md` for remote setup
- **Docker Docs**: [https://docs.docker.com](https://docs.docker.com)
- **Streamlit Docs**: [https://docs.streamlit.io](https://docs.streamlit.io)

---

## License

This project is for educational and demonstration purposes.
