#!/bin/bash
# AI IDS - Linux Deployment Script
# Run this script with: sudo bash deploy_local.sh

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}================================================${NC}"
echo -e "${CYAN}  AI Intrusion Detection System - Deployment   ${NC}"
echo -e "${CYAN}================================================${NC}"
echo ""

# Check if running with sudo
if [ "$EUID" -ne 0 ]; then 
    echo -e "${YELLOW}[!] This script requires root privileges for packet capture${NC}"
    echo -e "${YELLOW}[!] Please run with: sudo bash deploy_local.sh${NC}"
    exit 1
fi

# Check if Docker is installed
echo -e "${YELLOW}[*] Checking Docker installation...${NC}"
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    echo -e "${GREEN}[+] Docker found: $DOCKER_VERSION${NC}"
else
    echo -e "${RED}[!] ERROR: Docker is not installed${NC}"
    echo -e "${RED}    Install Docker with: curl -fsSL https://get.docker.com | sh${NC}"
    exit 1
fi

# Check if Docker daemon is running
echo -e "${YELLOW}[*] Checking if Docker is running...${NC}"
if docker ps &> /dev/null; then
    echo -e "${GREEN}[+] Docker daemon is running${NC}"
else
    echo -e "${RED}[!] ERROR: Docker daemon is not running${NC}"
    echo -e "${RED}    Start Docker with: sudo systemctl start docker${NC}"
    exit 1
fi

echo ""
echo -e "${CYAN}================================================${NC}"
echo -e "${CYAN}  Deployment Options                            ${NC}"
echo -e "${CYAN}================================================${NC}"
echo "1. Quick Start (default settings)"
echo "2. Custom Configuration (.env file)"
echo "3. Docker Compose (with volumes)"
echo ""

read -p "Select deployment option (1-3): " CHOICE

if [ "$CHOICE" == "2" ]; then
    echo ""
    echo -e "${YELLOW}[*] Checking for .env file...${NC}"
    if [ ! -f ".env" ]; then
        echo -e "${YELLOW}[!] .env file not found. Creating from template...${NC}"
        cp .env.example .env
        echo -e "${GREEN}[+] Created .env file. Please edit it and run this script again.${NC}"
        exit 0
    fi
    echo -e "${GREEN}[+] Using configuration from .env file${NC}"
fi

echo ""
echo -e "${CYAN}================================================${NC}"
echo -e "${CYAN}  Building Docker Image                         ${NC}"
echo -e "${CYAN}================================================${NC}"

echo -e "${YELLOW}[*] Building Docker image (this may take a few minutes)...${NC}"
docker build -t ai-ids:latest .

echo -e "${GREEN}[+] Docker image built successfully${NC}"

echo ""
echo -e "${CYAN}================================================${NC}"
echo -e "${CYAN}  Starting AI IDS Container                     ${NC}"
echo -e "${CYAN}================================================${NC}"

if [ "$CHOICE" == "3" ]; then
    echo -e "${YELLOW}[*] Starting with Docker Compose...${NC}"
    docker-compose up -d
else
    # Detect network interfaces
    echo ""
    echo -e "${YELLOW}[*] Detecting network interfaces...${NC}"
    echo -e "${CYAN}Available network interfaces:${NC}"
    
    # List interfaces
    INTERFACES=($(ip -o link show | awk -F': ' '{print $2}' | grep -v lo))
    
    for i in "${!INTERFACES[@]}"; do
        echo "  $((i+1)). ${INTERFACES[$i]}"
    done
    
    read -p "Select interface number (or press Enter for default: eth0): " INTERFACE_CHOICE
    
    if [ -n "$INTERFACE_CHOICE" ]; then
        SELECTED_INTERFACE="${INTERFACES[$((INTERFACE_CHOICE-1))]}"
    else
        SELECTED_INTERFACE="eth0"
    fi
    
    echo -e "${YELLOW}[*] Using network interface: $SELECTED_INTERFACE${NC}"
    echo -e "${YELLOW}[*] Starting container...${NC}"
    
    # Stop and remove existing container if it exists
    docker stop ai-ids-system 2>/dev/null || true
    docker rm ai-ids-system 2>/dev/null || true
    
    docker run -d \
        --name ai-ids-system \
        --privileged \
        --network host \
        -e NETWORK_INTERFACE="$SELECTED_INTERFACE" \
        -e STREAMLIT_PORT=8501 \
        -v "$(pwd):/app/data" \
        ai-ids:latest
fi

echo -e "${GREEN}[+] AI IDS is now running!${NC}"
echo ""
echo -e "${CYAN}================================================${NC}"
echo -e "${CYAN}  Access Information                            ${NC}"
echo -e "${CYAN}================================================${NC}"
echo -e "${GREEN}Dashboard URL: http://localhost:8501${NC}"
echo ""
echo -e "${CYAN}Useful commands:${NC}"
echo -e "  View logs:     ${NC}docker logs -f ai-ids-system"
echo -e "  Stop system:   ${NC}docker stop ai-ids-system"
echo -e "  Restart:       ${NC}docker restart ai-ids-system"
echo -e "  Remove:        ${NC}docker rm -f ai-ids-system"
echo ""
echo -e "${CYAN}================================================${NC}"

# Wait a few seconds
sleep 3
echo -e "${YELLOW}[*] Container is starting up...${NC}"
echo -e "${YELLOW}[*] Please wait 10-15 seconds, then open http://localhost:8501 in your browser${NC}"

echo ""
echo -e "${GREEN}[+] Deployment complete!${NC}"
