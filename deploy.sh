#!/bin/bash
# ============================================================================
# WPStore — Server Setup Script for GCP Compute Engine (Ubuntu/Debian)
# Run this ON the VM as root: sudo bash deploy.sh
# ============================================================================
set -e

APP_NAME="wpstore"
APP_DIR="/opt/wpstore"
REPO_URL="https://github.com/dhirajpatra/wpstore.git"
DOMAIN="dhanasutra.online"
USER_NAME="wpstore"  # dedicated system user to run the app

echo "=========================================="
echo "  WPStore Server Setup — $DOMAIN"
echo "=========================================="

# ─── 1. System packages ─────────────────────────────────────────────────────
echo "[1/8] Installing system packages..."
apt-get update -qq
apt-get install -y -qq python3 python3-venv python3-pip nginx git certbot python3-certbot-nginx ufw

# ─── 2. Create app user ─────────────────────────────────────────────────────
echo "[2/8] Creating app user..."
if ! id "$USER_NAME" &>/dev/null; then
    useradd --system --shell /bin/bash --home $APP_DIR --create-home $USER_NAME
fi

# ─── 3. Clone / pull repo ───────────────────────────────────────────────────
echo "[3/8] Cloning repository..."
if [ -d "$APP_DIR/.git" ]; then
    cd $APP_DIR
    git pull origin main || git pull origin master
else
    rm -rf $APP_DIR/*
    git clone $REPO_URL $APP_DIR
fi
chown -R $USER_NAME:$USER_NAME $APP_DIR

# ─── 4. Python virtual environment ──────────────────────────────────────────
echo "[4/8] Setting up Python environment..."
cd $APP_DIR
sudo -u $USER_NAME python3 -m venv .venv
sudo -u $USER_NAME .venv/bin/pip install --upgrade pip -q
sudo -u $USER_NAME .venv/bin/pip install -r requirements.txt -q

# ─── 5. Create .env if missing ──────────────────────────────────────────────
echo "[5/8] Setting up environment file..."
if [ ! -f "$APP_DIR/.env" ]; then
    SECRET=$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')
    cat > $APP_DIR/.env << ENVEOF
DEBUG=False
SECRET_KEY=$SECRET
ALLOWED_HOSTS=$DOMAIN,www.$DOMAIN,34.29.195.215,localhost
CSRF_TRUSTED_ORIGINS=https://$DOMAIN,https://www.$DOMAIN
SITE_URL=https://$DOMAIN

# Razorpay (fill in your keys)
RAZORPAY_KEY_ID=
RAZORPAY_KEY_SECRET=

# Email (fill in for production)
# EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
# EMAIL_HOST=smtp.gmail.com
# EMAIL_PORT=587
# EMAIL_HOST_USER=
# EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=WPStore <noreply@$DOMAIN>
ADMIN_EMAIL=admin@$DOMAIN
ENVEOF
    chown $USER_NAME:$USER_NAME $APP_DIR/.env
    echo "  → Created .env with auto-generated SECRET_KEY"
    echo "  → IMPORTANT: Edit $APP_DIR/.env to add Razorpay & email keys"
else
    echo "  → .env already exists, skipping"
fi

# ─── 6. Django setup ────────────────────────────────────────────────────────
echo "[6/8] Running Django setup..."
cd $APP_DIR
sudo -u $USER_NAME .venv/bin/python manage.py collectstatic --noinput
sudo -u $USER_NAME .venv/bin/python manage.py migrate --noinput

# Create media directory
sudo -u $USER_NAME mkdir -p $APP_DIR/media

# ─── 7. Gunicorn systemd service ────────────────────────────────────────────
echo "[7/8] Configuring gunicorn service..."
cat > /etc/systemd/system/$APP_NAME.service << SVCEOF
[Unit]
Description=WPStore Django (gunicorn)
After=network.target

[Service]
User=$USER_NAME
Group=$USER_NAME
WorkingDirectory=$APP_DIR
ExecStart=$APP_DIR/.venv/bin/gunicorn wpstore.wsgi:application \\
    --bind unix:/run/$APP_NAME.sock \\
    --workers 3 \\
    --timeout 120 \\
    --access-logfile /var/log/$APP_NAME/access.log \\
    --error-logfile /var/log/$APP_NAME/error.log

Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
SVCEOF

# Create log directory
mkdir -p /var/log/$APP_NAME
chown $USER_NAME:$USER_NAME /var/log/$APP_NAME

# Socket directory
cat > /etc/tmpfiles.d/$APP_NAME.conf << TMPEOF
d /run 0755 root root -
TMPEOF

systemctl daemon-reload
systemctl enable $APP_NAME
systemctl restart $APP_NAME
echo "  → Gunicorn service started"

# ─── 8. Nginx configuration ─────────────────────────────────────────────────
echo "[8/8] Configuring nginx..."
cat > /etc/nginx/sites-available/$APP_NAME << NGXEOF
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;

    # Static files (served by nginx directly)
    location /static/ {
        alias $APP_DIR/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # Media files
    location /media/ {
        alias $APP_DIR/media/;
        expires 7d;
    }

    # Proxy to gunicorn
    location / {
        proxy_pass http://unix:/run/$APP_NAME.sock;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_redirect off;
        client_max_body_size 20M;
    }
}
NGXEOF

# Enable site, disable default
ln -sf /etc/nginx/sites-available/$APP_NAME /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

nginx -t && systemctl restart nginx
echo "  → Nginx configured and restarted"

# ─── Firewall ───────────────────────────────────────────────────────────────
ufw allow 'Nginx Full' 2>/dev/null || true
ufw allow OpenSSH 2>/dev/null || true

echo ""
echo "=========================================="
echo "  ✅ DEPLOYMENT COMPLETE!"
echo "=========================================="
echo ""
echo "  Site: http://$DOMAIN  (HTTP — set up SSL next)"
echo "  IP:   http://34.29.195.215"
echo ""
echo "  Next steps:"
echo "  1. Point DNS: $DOMAIN A record → 34.29.195.215"
echo "  2. Run SSL:   sudo certbot --nginx -d $DOMAIN -d www.$DOMAIN"
echo "  3. Edit keys: sudo nano $APP_DIR/.env"
echo "  4. Superuser: cd $APP_DIR && sudo -u $USER_NAME .venv/bin/python manage.py createsuperuser"
echo "  5. Redeploy:  cd $APP_DIR && sudo git pull && sudo -u $USER_NAME .venv/bin/python manage.py collectstatic --noinput && sudo systemctl restart $APP_NAME"
echo ""
