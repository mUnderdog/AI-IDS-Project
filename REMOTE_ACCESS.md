# Remote Access Setup Guide

This guide provides detailed instructions for setting up remote access to your AI IDS dashboard, perfect for demos, presentations, or remote monitoring.

## Table of Contents

- [Overview](#overview)
- [Cloudflare Tunnel (Recommended)](#cloudflare-tunnel-recommended)
- [ngrok](#ngrok)
- [SSH Tunneling](#ssh-tunneling)
- [Port Forwarding](#port-forwarding)
- [Security Considerations](#security-considerations)

---

## Overview

Remote access allows you to expose your local IDS dashboard to the internet securely. This is useful for:

- 🎯 **Demos & Presentations**: Show your IDS to others remotely
- 👥 **Collaborative Analysis**: Share access with team members
- 📱 **Mobile Access**: Monitor from your phone/tablet
- 🌍 **Remote Monitoring**: Access from anywhere

### Comparison of Methods

| Method | Free | Easy | Secure | Speed | Best For |
|--------|------|------|--------|-------|----------|
| **Cloudflare Tunnel** | ✅ | ✅✅ | ✅✅✅ | ✅✅ | Demos, Presentations |
| **ngrok** | ⚠️ Limited | ✅✅✅ | ✅✅ | ✅✅ | Quick Testing |
| **SSH Tunnel** | ✅ | ⚠️ | ✅✅✅ | ✅ | Secure Access |
| **Port Forwarding** | ✅ | ❌ | ⚠️ | ✅✅✅ | Advanced Users |

---

## Cloudflare Tunnel (Recommended)

Cloudflare Tunnel creates a secure connection from your local machine to Cloudflare's network without opening ports.

### Advantages
- ✅ **Completely free** with no time limits
- ✅ **No account required** for basic use
- ✅ **Automatic HTTPS** with valid SSL certificate
- ✅ **DDoS protection** built-in
- ✅ **No port forwarding** needed

### Installation

#### Windows

**Method 1: Download Binary**
```powershell
# Download latest release
Invoke-WebRequest -Uri "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" -OutFile cloudflared.exe

# Verify download
.\cloudflared.exe --version
```

**Method 2: Using Winget**
```powershell
winget install cloudflare.cloudflared
```

#### Linux

**Method 1: Download Binary**
```bash
# Download for your architecture
# For 64-bit Linux:
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64

# Make executable
chmod +x cloudflared-linux-amd64

# Move to PATH (optional)
sudo mv cloudflared-linux-amd64 /usr/local/bin/cloudflared

# Verify
cloudflared --version
```

**Method 2: Package Manager (Debian/Ubuntu)**
```bash
# Add Cloudflare GPG key
curl -L https://pkg.cloudflare.com/cloudflare-main.gpg | sudo tee /usr/share/keyrings/cloudflare-archive-keyring.gpg >/dev/null

# Add repository
echo "deb [signed-by=/usr/share/keyrings/cloudflare-archive-keyring.gpg] https://pkg.cloudflare.com/cloudflared $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/cloudflared.list

# Install
sudo apt-get update
sudo apt-get install cloudflared
```

### Quick Start

1. **Start your IDS**:
   ```bash
   # Make sure your IDS is running on localhost:8501
   docker-compose up -d
   ```

2. **Create Tunnel**:
   ```bash
   # Windows
   .\cloudflared.exe tunnel --url http://localhost:8501
   
   # Linux
   cloudflared tunnel --url http://localhost:8501
   ```

3. **Get Public URL**:
   ```
   +--------------------------------------------------------------------------------------------+
   |  Your quick Tunnel has been created! Visit it at (it may take some time to be reachable): |
   |  https://random-name-1234.trycloudflare.com                                               |
   +--------------------------------------------------------------------------------------------+
   ```

4. **Share the URL** with anyone who needs access!

### Advanced Configuration

For permanent tunnels with custom domains (requires free Cloudflare account):

```bash
# Login to Cloudflare
cloudflared tunnel login

# Create named tunnel
cloudflared tunnel create ai-ids

# Configure tunnel
cat > ~/.cloudflared/config.yml << EOF
tunnel: ai-ids
credentials-file: ~/.cloudflared/<tunnel-id>.json

ingress:
  - hostname: ai-ids.yourdomain.com
    service: http://localhost:8501
  - service: http_status:404
EOF

# Run tunnel
cloudflared tunnel run ai-ids
```

### Running as a Service

**Windows**:
```powershell
# Install as service
.\cloudflared.exe service install

# Start service
.\cloudflared.exe service start
```

**Linux (systemd)**:
```bash
# Install service
sudo cloudflared service install

# Start and enable
sudo systemctl start cloudflared
sudo systemctl enable cloudflared
```

---

## ngrok

ngrok provides instant public URLs for local services.

### Installation

#### Windows
```powershell
# Using Chocolatey
choco install ngrok

# Or download from https://ngrok.com/download
```

#### Linux
```bash
# Download
wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz

# Extract
tar xvzf ngrok-v3-stable-linux-amd64.tgz

# Move to PATH
sudo mv ngrok /usr/local/bin/
```

### Quick Start

1. **Sign up** (optional but recommended):
   - Visit [https://dashboard.ngrok.com/signup](https://dashboard.ngrok.com/signup)
   - Free tier: 1 online ngrok process, 40 connections/minute

2. **Authenticate** (if signed up):
   ```bash
   ngrok config add-authtoken <your-auth-token>
   ```

3. **Start Tunnel**:
   ```bash
   ngrok http 8501
   ```

4. **Access Dashboard**:
   ```
   ngrok                                                          
   
   Session Status                online
   Account                       your-account (Plan: Free)
   Version                       3.x.x
   Region                        United States (us)
   Latency                       -
   Web Interface                 http://127.0.0.1:4040
   Forwarding                    https://abcd-1234.ngrok.io -> http://localhost:8501
   
   Connections                   ttl     opn     rt1     rt5     p50     p90
                                 0       0       0.00    0.00    0.00    0.00
   ```

5. **Share URL**: `https://abcd-1234.ngrok.io`

### Advanced Features

**Custom Domain** (paid plans):
```bash
ngrok http --domain=ai-ids.yourdomain.com 8501
```

**Basic Auth**:
```bash
ngrok http 8501 --basic-auth="username:password"
```

**Web Inspection Interface**:
- Access `http://127.0.0.1:4040` to inspect HTTP requests in real-time

---

## SSH Tunneling

Use SSH reverse tunneling if you have access to a remote server.

### Requirements
- Remote server with SSH access
- SSH server with `GatewayPorts` enabled

### Setup

1. **On Remote Server** (edit `/etc/ssh/sshd_config`):
   ```
   GatewayPorts yes
   ```
   
   Restart SSH:
   ```bash
   sudo systemctl restart sshd
   ```

2. **From Local Machine**:
   ```bash
   # Create reverse tunnel
   ssh -R 8501:localhost:8501 user@your-server.com
   
   # Keep alive
   ssh -R 8501:localhost:8501 -N -o ServerAliveInterval=60 user@your-server.com
   ```

3. **Access Dashboard**:
   ```
   http://your-server.com:8501
   ```

### Persistent Tunnel (Linux)

Create systemd service:

```bash
# Create service file
sudo nano /etc/systemd/system/ids-tunnel.service
```

```ini
[Unit]
Description=IDS SSH Tunnel
After=network.target

[Service]
Type=simple
User=youruser
ExecStart=/usr/bin/ssh -R 8501:localhost:8501 -N -o ServerAliveInterval=60 user@your-server.com
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable ids-tunnel
sudo systemctl start ids-tunnel
```

---

## Port Forwarding

Forward port 8501 through your router to allow direct access.

> [!CAUTION]
> **Security Risk**: Exposing ports directly is less secure. Use only with proper firewall rules and authentication.

### Steps

1. **Find Your Local IP**:
   ```bash
   # Windows
   ipconfig
   
   # Linux
   ip addr show
   ```

2. **Access Router Admin**:
   - Usually `http://192.168.1.1` or `http://192.168.0.1`
   - Login with admin credentials

3. **Configure Port Forwarding**:
   - External Port: `8501`
   - Internal IP: Your machine's local IP
   - Internal Port: `8501`
   - Protocol: `TCP`

4. **Get Public IP**:
   ```bash
   curl ifconfig.me
   ```

5. **Access Dashboard**:
   ```
   http://your-public-ip:8501
   ```

### Security Hardening

If using port forwarding, implement these security measures:

**1. Add Authentication to Streamlit**:

Create `secrets.toml`:
```toml
# .streamlit/secrets.toml
[passwords]
admin = "your-secure-password"
```

Update `app.py`:
```python
import streamlit as st

def check_password():
    def password_entered():
        if st.session_state["password"] == st.secrets["passwords"]["admin"]:
            st.session_state["password_correct"] = True
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        st.error("😕 Password incorrect")
        return False
    else:
        return True

if check_password():
    # Your dashboard code
    st.title("AI IDS Dashboard")
    # ...
```

**2. Use Firewall Rules**:
```bash
# Linux (iptables) - allow only specific IPs
sudo iptables -A INPUT -p tcp --dport 8501 -s trusted-ip -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 8501 -j DROP
```

---

## Security Considerations

### Best Practices

1. **Use HTTPS**: Always use Cloudflare Tunnel or ngrok for automatic SSL
2. **Limit Access**: Use authentication or IP whitelisting
3. **Monitor Logs**: Watch for suspicious access patterns
4. **Rotate URLs**: Change ngrok/Cloudflare URLs regularly
5. **Time-Limited Access**: Close tunnels when not in use

### Recommended Approach

For different scenarios:

| Scenario | Recommended Method | Why |
|----------|-------------------|-----|
| **Quick Demo** | Cloudflare Tunnel (temporary) | Free, secure, no setup |
| **Presentation** | ngrok with auth | Professional URL, access control |
| **Team Access** | Cloudflare Tunnel (permanent) | Reliable, custom domain option |
| **Private Access** | SSH Tunnel | Maximum security |

### What NOT to Do

❌ **Don't** expose port 8501 directly without authentication  
❌ **Don't** share ngrok URLs publicly without basic auth  
❌ **Don't** use the same tunnel URL indefinitely  
❌ **Don't** disable HTTPS/SSL  
❌ **Don't** run tunnels on sensitive production networks

---

## Comparison Chart

### Feature Comparison

| Feature | Cloudflare | ngrok | SSH | Port Forward |
|---------|-----------|-------|-----|--------------|
| **Cost** | Free | Free (limited) | Free | Free |
| **Setup Time** | 2 min | 1 min | 10 min | 15 min |
| **Auto HTTPS** | ✅ | ✅ | ❌ | ❌ |
| **Custom Domain** | ✅ (paid) | ✅ (paid) | ✅ | ✅ |
| **No Installation** | ❌ | ❌ | ✅ (has SSH) | ✅ |
| **Firewall Bypass** | ✅ | ✅ | ✅ | ❌ |
| **Speed** | Fast | Fast | Medium | Fastest |
| **Reliability** | ✅✅✅ | ✅✅ | ✅ | ✅✅ |

---

## Troubleshooting

### Cloudflare Tunnel Issues

**Problem**: "Failed to connect to Cloudflare"
```bash
# Check connectivity
ping cloudflare.com

# Try different protocol
cloudflared tunnel --url http://localhost:8501 --protocol http2
```

**Problem**: Tunnel URL not accessible
- Wait 30 seconds after tunnel creation
- Check if IDS is running: `curl http://localhost:8501`
- Check firewall isn't blocking cloudflared

### ngrok Issues

**Problem**: "Too many connections"
- Free tier limit: 40 connections/minute
- Solution: Sign up for free account or use Cloudflare

**Problem**: Tunnel closes unexpectedly
```bash
# Keep terminal open or run in background
nohup ngrok http 8501 &
```

### SSH Tunnel Issues

**Problem**: "Permission denied"
```bash
# Check SSH connection first
ssh user@your-server.com

# Use key authentication
ssh -i ~/.ssh/id_rsa -R 8501:localhost:8501 user@your-server.com
```

---

## Quick Reference Commands

### Cloudflare Tunnel
```bash
# Start temporary tunnel
cloudflared tunnel --url http://localhost:8501

# Start background
cloudflared tunnel --url http://localhost:8501 &

# Stop
pkill cloudflared  # Linux/Mac
taskkill /F /IM cloudflared.exe  # Windows
```

### ngrok
```bash
# Start tunnel
ngrok http 8501

# With auth
ngrok http 8501 --basic-auth="user:pass"

# With subdomain (requires paid)
ngrok http 8501 --subdomain=my-ids
```

### SSH Tunnel
```bash
# Basic
ssh -R 8501:localhost:8501 user@server

# Background with keepalive
ssh -R 8501:localhost:8501 -f -N -o ServerAliveInterval=60 user@server

# Kill tunnel
pkill -f "ssh -R 8501"
```

---

## Additional Resources

- **Cloudflare Tunnel Docs**: [https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/)
- **ngrok Docs**: [https://ngrok.com/docs](https://ngrok.com/docs)
- **SSH Tunneling Guide**: [https://www.ssh.com/academy/ssh/tunneling](https://www.ssh.com/academy/ssh/tunneling)

---

**Need Help?** If you encounter issues, check the main [README_DEPLOYMENT.md](README_DEPLOYMENT.md) troubleshooting section.
