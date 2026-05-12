# Hosting Guide — Portfolio Website

Flask app, two dependencies (`Flask`, `python-dotenv`), no database. Can be deployed anywhere Python runs.

---

## Option 1 — Render (Recommended, free tier)

Render auto-deploys from GitHub on every push. No config files needed beyond what's already in the repo.

**Steps:**

1. Push the repo to GitHub if you haven't already.
2. Go to [render.com](https://render.com) → New → Web Service.
3. Connect your GitHub repo.
4. Set the following:

   | Field | Value |
   |---|---|
   | Environment | Python 3 |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `gunicorn app:app` |

5. Add environment variables (Environment tab):

   | Key | Value |
   |---|---|
   | `SECRET_KEY` | any long random string |
   | `FLASK_DEBUG` | `0` |

6. Click **Deploy**. Render gives you a free `.onrender.com` subdomain.

> **Free tier note:** the service spins down after 15 minutes of inactivity. First request after sleep takes ~30 seconds. Upgrade to the $7/month plan to keep it always-on.

Add `gunicorn` to `requirements.txt`:
```
Flask==3.0.3
python-dotenv==1.0.1
gunicorn==22.0.0
```

---

## Option 2 — Railway

Similar to Render, slightly faster cold starts on the free tier.

1. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub.
2. Select your repo. Railway detects Python automatically.
3. Set the start command under Settings → Deploy:
   ```
   gunicorn app:app
   ```
4. Add `SECRET_KEY` under Variables.
5. Railway provides a free `.up.railway.app` subdomain. Custom domain available on paid plan ($5/month).

---

## Option 3 — VPS (DigitalOcean / Hetzner / Linode)

Full control. Cheapest option long-term ($4–6/month for a basic droplet).

### 1. Provision the server

Create an Ubuntu 22.04 droplet. SSH in as root, then:

```bash
apt update && apt upgrade -y
apt install python3-pip python3-venv nginx -y
```

### 2. Upload the project

```bash
# From your local machine
scp -r /path/to/portfolio_website root@YOUR_SERVER_IP:/var/www/portfolio
```

Or clone from GitHub directly on the server:

```bash
git clone https://github.com/Tblqck/YOUR_REPO /var/www/portfolio
```

### 3. Set up the Python environment

```bash
cd /var/www/portfolio
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

### 4. Create a `.env` file

```bash
cat > /var/www/portfolio/.env << 'EOF'
SECRET_KEY=your-long-random-secret-key
FLASK_DEBUG=0
EOF
```

### 5. Create a systemd service

```bash
cat > /etc/systemd/system/portfolio.service << 'EOF'
[Unit]
Description=Portfolio Flask App
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/portfolio
Environment="PATH=/var/www/portfolio/venv/bin"
ExecStart=/var/www/portfolio/venv/bin/gunicorn --workers 2 --bind 127.0.0.1:8000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable portfolio
systemctl start portfolio
```

### 6. Configure Nginx as a reverse proxy

```bash
cat > /etc/nginx/sites-available/portfolio << 'EOF'
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location /static/ {
        alias /var/www/portfolio/static/;
        expires 30d;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
EOF

ln -s /etc/nginx/sites-available/portfolio /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
```

### 7. Add HTTPS (free via Let's Encrypt)

```bash
apt install certbot python3-certbot-nginx -y
certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

Certbot auto-renews. Done.

---

## Custom Domain (any platform)

1. Buy a domain from Namecheap, Cloudflare, or any registrar.
2. Add a DNS A record pointing to your server IP (VPS), or a CNAME pointing to your Render/Railway subdomain.
3. In Render or Railway, add the custom domain under the project settings — they handle the SSL certificate automatically.

DNS propagation takes up to 48 hours but is usually under 30 minutes.

---

## Updating the site

**Render / Railway:** push to GitHub → auto-deploys.

**VPS:**
```bash
cd /var/www/portfolio
git pull
systemctl restart portfolio
```

If you only changed `data/projects.json` or static files, a restart isn't strictly necessary — Flask reads JSON on each request. But restart anyway to be safe.

---

## Quick reference

| Platform | Cost | Cold start | Custom domain | Best for |
|---|---|---|---|---|
| Render | Free / $7+ | Yes (free tier) | Yes (paid) | Zero-config deploys |
| Railway | Free credits / $5+ | Minimal | Yes (paid) | Faster than Render |
| VPS | $4–6/month | None | Yes (free SSL) | Full control, long-term |
