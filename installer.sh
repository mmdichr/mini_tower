#!/bin/bash

set -e
command_exists() {
    command -v "$1" >/dev/null 2>&1
}
log() {
    echo "[INFO] $1"
}
error() {
    echo "[ERROR] $1"
    exit 1
}
if [ "$EUID" -ne 0 ]; then
    error "This script must be run as root (use sudo)."
fi
log "Updating package lists..."
apt update || error "Failed to update package lists."
log "Installing system dependencies..."
apt install -y libpq-dev python3-dev build-essential python3-pip || error "Failed to install system dependencies."
if ! command_exists python3; then
    log "Installing Python 3..."
    apt install -y python3 || error "Failed to install Python 3."
else
    log "Python 3 already installed."
fi

if ! command_exists go; then
    log "Installing Go..."
    wget https://golang.org/dl/go1.22.5.linux-amd64.tar.gz -O /tmp/go.tar.gz || error "Failed to download Go."
    tar -C /usr/local -xzf /tmp/go.tar.gz || error "Failed to extract Go."
    echo 'export PATH=$PATH:/usr/local/go/bin' >> /etc/profile
    export PATH=$PATH:/usr/local/go/bin
    rm /tmp/go.tar.gz
else
    log "Go already installed."
fi

log "Installing Go-based tools..."
go install github.com/lc/gau/v2/cmd/gau@latest || error "Failed to install gau."
go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest || error "Failed to install httpx."
go install -v github.com/projectdiscovery/dnsx/cmd/dnsx@latest || error "Failed to install dnsx."
go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest || error "Failed to install subfinder."
go install github.com/tomnomnom/waybackurls@latest || error "Failed to install waybackurls."
go install github.com/ImAyrix/cut-cdn@latest || error "Failed to install cut-cdn."

export PATH=$PATH:$HOME/go/bin
echo 'export PATH=$PATH:$HOME/go/bin' >> ~/.bashrc
log "Installing Python packages..."
pip3 install fastapi uvicorn mongoengine requests psycopg2-binary beautifulsoup4 flask || error "Failed to install Python packages."
log "Verifying installations..."
for cmd in gau httpx dnsx subfinder waybackurls cut-cdn; do
    if command_exists "$cmd"; then
        log "$cmd installed successfully."
    else
        error "$cmd installation failed."
    fi
done

for pkg in fastapi uvicorn mongoengine requests psycopg2 bs4 flask; do
    if python3 -c "import $pkg" 2>/dev/null; then
        log "Python package $pkg installed successfully."
    else
        error "Python package $pkg installation failed."
    fi
done

log "Installation and setup completed successfully!"
