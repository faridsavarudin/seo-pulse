#!/usr/bin/env bash
# Run once on a fresh Ubuntu VPS (Oracle Cloud: user "ubuntu"). Idempotent.
set -euo pipefail

REPO_URL="${REPO_URL:-https://github.com/faridsavarudin/seo-pulse.git}"
APP_DIR="$HOME/seo-pulse"

# Docker (official convenience script; supports amd64 and arm64)
command -v docker >/dev/null || curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker "$USER"

# Oracle Ubuntu images ship iptables rules that reject everything except SSH.
for port in 80 443; do
  sudo iptables -C INPUT -p tcp --dport "$port" -j ACCEPT 2>/dev/null \
    || sudo iptables -I INPUT 5 -p tcp --dport "$port" -j ACCEPT
done
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq iptables-persistent >/dev/null
sudo netfilter-persistent save >/dev/null

# 1 GB swap as a safety net
if ! swapon --show | grep -q /swapfile; then
  sudo fallocate -l 1G /swapfile && sudo chmod 600 /swapfile
  sudo mkswap /swapfile >/dev/null && sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi

[ -d "$APP_DIR/.git" ] || git clone "$REPO_URL" "$APP_DIR"
cd "$APP_DIR"
if [ ! -f .env ]; then
  cp .env.example .env
  sed -i "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(openssl rand -hex 16)/" .env
  sed -i "s/^API_TOKEN=.*/API_TOKEN=$(openssl rand -hex 24)/" .env
  echo "Generated .env with random secrets. Edit SITE_ADDRESS for a real domain."
fi

sudo docker compose up -d --build
sleep 10
curl -fsS localhost/api/health && echo " <- API healthy"
