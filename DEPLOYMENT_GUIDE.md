# 🚀 Deployment Guide for sutrhs.in

This guide will help you deploy your Document Management Suite to sutrhs.in.

## 📋 Prerequisites

Before deploying, ensure you have:
- SSH access to your server (sutrhs.in)
- Domain name configured (sutrhs.in)
- Root or sudo access on the server

## 🔧 Deployment Options

### Option 1: Deploy to VPS/Dedicated Server (Recommended)

#### Step 1: Prepare Your Server

```bash
# SSH into your server
ssh your_username@sutrhs.in

# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python and required system packages
sudo apt install -y python3 python3-pip python3-venv nginx poppler-utils

# Install supervisor for process management
sudo apt install -y supervisor
```

#### Step 2: Upload Your Application

**Method A: Using Git (Recommended)**
```bash
# Install git if not already installed
sudo apt install -y git

# Clone or create your project directory
cd /var/www/
sudo mkdir converter
sudo chown $USER:$USER converter
cd converter

# Upload your files using git, or continue to Method B
```

**Method B: Using SCP/SFTP**
```bash
# From your local machine (Windows PowerShell or Terminal)
# Navigate to your project directory
cd C:\xampp\htdocs\Converter

# Upload files to server
scp -r * your_username@sutrhs.in:/var/www/converter/
```

**Method C: Using FileZilla/WinSCP**
- Download FileZilla or WinSCP
- Connect to sutrhs.in using SFTP
- Upload all files to `/var/www/converter/`

#### Step 3: Set Up Python Environment

```bash
# SSH into your server
ssh your_username@sutrhs.in

# Navigate to project directory
cd /var/www/converter

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Gunicorn (production WSGI server)
pip install gunicorn
```

#### Step 4: Create Gunicorn Service

Create a systemd service file:

```bash
sudo nano /etc/systemd/system/converter.service
```

Add the following content:

```ini
[Unit]
Description=Document Converter Flask App
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/converter
Environment="PATH=/var/www/converter/venv/bin"
ExecStart=/var/www/converter/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:5000 app:app --timeout 300

[Install]
WantedBy=multi-user.target
```

Save and exit (Ctrl+X, Y, Enter)

```bash
# Set permissions
sudo chown -R www-data:www-data /var/www/converter

# Enable and start the service
sudo systemctl enable converter
sudo systemctl start converter
sudo systemctl status converter
```

#### Step 5: Configure Nginx

Create Nginx configuration:

```bash
sudo nano /etc/nginx/sites-available/sutrhs.in
```

Add this configuration:

```nginx
server {
    listen 80;
    server_name sutrhs.in www.sutrhs.in;
    client_max_body_size 50M;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;
        proxy_connect_timeout 300s;
    }

    location /static {
        alias /var/www/converter/static;
        expires 30d;
    }
}
```

Enable the site:

```bash
# Create symbolic link
sudo ln -s /etc/nginx/sites-available/sutrhs.in /etc/nginx/sites-enabled/

# Test Nginx configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

#### Step 6: Set Up SSL (HTTPS) - Recommended

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d sutrhs.in -d www.sutrhs.in

# Certificate will auto-renew. Test renewal:
sudo certbot renew --dry-run
```

---

### Option 2: Deploy to cPanel/Shared Hosting

#### Step 1: Upload Files

1. Log in to your cPanel at https://sutrhs.in/cpanel or https://sutrhs.in:2083
2. Open **File Manager**
3. Navigate to `public_html` or `www` directory
4. Click **Upload** and upload all your project files
5. Or use FTP client to upload files

#### Step 2: Set Up Python Application

1. In cPanel, find **Setup Python App** or **Python Selector**
2. Click **Create Application**
3. Configure:
   - **Python Version**: 3.8 or higher
   - **Application Root**: `/home/username/converter` (or your directory)
   - **Application URL**: Leave blank for domain root or set subdirectory
   - **Application Startup File**: `app.py`
   - **Application Entry Point**: `app`

4. Click **Create**

#### Step 3: Install Dependencies

1. In the Python App configuration, click **Run Pip Install**
2. Or enter the virtual environment and run:
   ```bash
   source /home/username/converter/venv/bin/activate
   pip install -r requirements.txt
   ```

#### Step 4: Configure .htaccess

Create `.htaccess` in your public_html:

```apache
RewriteEngine On
RewriteBase /
RewriteRule ^$ http://127.0.0.1:5000/ [P,L]
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.*)$ http://127.0.0.1:5000/$1 [P,L]
```

#### Step 5: Start Application

In cPanel Python App manager, click **Start** or **Restart**

---

### Option 3: Deploy to Cloud Platforms

#### Deploy to DigitalOcean/Linode/AWS EC2

1. Create a droplet/instance with Ubuntu 22.04
2. Point sutrhs.in DNS to the server IP
3. Follow **Option 1** steps above

#### Deploy to PythonAnywhere

1. Create account at pythonanywhere.com
2. Upload files via Files tab
3. Create web app with Flask configuration
4. Point sutrhs.in to pythonanywhere CNAME

#### Deploy to Heroku

1. Install Heroku CLI
2. Create `Procfile` (see files below)
3. Run deployment commands (see below)

---

## 📝 Additional Configuration Files

### For Production Deployment

You'll need these additional files (I'll create them for you):

1. **Procfile** - For Heroku/cloud platforms
2. **wsgi.py** - WSGI entry point
3. **gunicorn_config.py** - Gunicorn settings
4. **.env.example** - Environment variables template
5. **nginx.conf** - Nginx configuration

---

## 🔒 Security Checklist

- [ ] Change Flask secret key (if using sessions)
- [ ] Disable debug mode in production
- [ ] Set up HTTPS/SSL
- [ ] Configure firewall (UFW)
- [ ] Set proper file permissions
- [ ] Keep dependencies updated
- [ ] Set up regular backups
- [ ] Configure rate limiting

---

## 🧪 Testing Your Deployment

After deployment, test these endpoints:

1. **Homepage**: https://sutrhs.in/
2. **Health Check**: https://sutrhs.in/api/health
3. **Upload and convert a test file**
4. **Check server logs** for any errors

---

## 📊 Monitoring and Logs

### View Application Logs

```bash
# Systemd service logs
sudo journalctl -u converter -f

# Nginx access logs
sudo tail -f /var/log/nginx/access.log

# Nginx error logs
sudo tail -f /var/log/nginx/error.log
```

### Restart Application

```bash
# Restart Flask app
sudo systemctl restart converter

# Restart Nginx
sudo systemctl restart nginx
```

---

## 🆘 Troubleshooting

### Application Won't Start

```bash
# Check service status
sudo systemctl status converter

# Check logs
sudo journalctl -u converter -n 50

# Verify Python environment
source /var/www/converter/venv/bin/activate
python -c "import flask; print(flask.__version__)"
```

### 502 Bad Gateway

- Check if Gunicorn is running: `sudo systemctl status converter`
- Check Nginx configuration: `sudo nginx -t`
- Check port binding in Gunicorn

### File Upload Errors

- Check disk space: `df -h`
- Verify file permissions: `ls -la /var/www/converter`
- Check Nginx client_max_body_size

### PDF Conversion Fails

- Ensure poppler is installed: `which pdftoppm`
- Install if missing: `sudo apt install poppler-utils`

---

## 📞 Need Help?

- Check application logs
- Verify all dependencies are installed
- Ensure proper file permissions
- Contact your hosting support if using shared hosting

---

## 🎉 Post-Deployment

Once deployed successfully:

1. Test all conversion features
2. Monitor server resources (CPU, RAM, Disk)
3. Set up automated backups
4. Configure domain email (optional)
5. Add Google Analytics (optional)

**Your application should now be live at https://sutrhs.in!** 🚀

