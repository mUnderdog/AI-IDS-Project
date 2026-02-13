# Cloudflare Tunnel Setup - Step by Step Guide

## Quick Setup (5 minutes)

### Step 1: Download Cloudflared

**Windows PowerShell**:
```powershell
# Download to your project directory
cd "D:\Disk D\Study Material\AI & ML\AI_IDS Project"

Invoke-WebRequest -Uri "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" -OutFile cloudflared.exe

# Verify download
.\cloudflared.exe --version
```

### Step 2: Start Your IDS

```powershell
# Open PowerShell as Administrator
python run_ids.py
```

Wait for dashboard to open at http://localhost:8501

### Step 3: Start Tunnel

**Open a NEW PowerShell window** (keep the first one running):

```powershell
# Navigate to project directory
cd "D:\Disk D\Study Material\AI & ML\AI_IDS Project"

# Start tunnel
.\cloudflared.exe tunnel --url http://localhost:8501
```

### Step 4: Get Your Public URL

You'll see output like:
```
+--------------------------------------------------------------------------------------------+
|  Your quick Tunnel has been created! Visit it at (it may take some time to be reachable): |
|  https://kind-silence-abc123.trycloudflare.com                                            |
+--------------------------------------------------------------------------------------------+
```

**Copy that URL** and share it with anyone!

### Step 5: Share & Demo

- Send the URL to viewers via email, Slack, etc.
- They can access your IDS dashboard from anywhere
- Everything works exactly like localhost

### Step 6: Stop Tunnel (After Demo)

- Press **Ctrl+C** in the cloudflared window
- Tunnel closes immediately
- Your IDS keeps running locally

---

## Advanced: Permanent Tunnel (Optional)

For a permanent URL that doesn't change:

1. Create free Cloudflare account: https://dash.cloudflare.com/sign-up
2. Login via cloudflared:
   ```powershell
   .\cloudflared.exe tunnel login
   ```
3. Create named tunnel:
   ```powershell
   .\cloudflared.exe tunnel create ai-ids
   ```
4. Get permanent URL: `https://ai-ids-abc123.trycloudflare.com`

---

## Troubleshooting

**Problem**: "tunnel --url is going away soon"

**Solution**: This is just a warning, it still works fine. For permanent solution, use named tunnels (see Advanced above).

---

**Problem**: URL not accessible after creation

**Solution**: 
- Wait 10-30 seconds for tunnel to fully establish
- Verify IDS is running at http://localhost:8501
- Check firewall isn't blocking cloudflared

---

**Problem**: "connection refused"

**Solution**:
- Ensure Streamlit is running (check http://localhost:8501 works)
- Restart cloudflared
- Check if port 8501 is correct

---

## Security Note

✅ **Safe for demos**: Cloudflare Tunnel is secure and professional

⚠️ **For production**: Add authentication to your Streamlit app

See main README_DEPLOYMENT.md for authentication setup.

---

**Ready to try it? Just download cloudflared and follow the steps above!**
