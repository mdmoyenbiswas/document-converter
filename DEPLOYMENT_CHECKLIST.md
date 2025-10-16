# ✅ Deployment Checklist for sutrhs.in

Use this checklist to ensure a smooth deployment process.

## 📋 Pre-Deployment

### Local Preparation
- [ ] All code is tested and working locally
- [ ] All files are backed up
- [ ] `requirements.txt` is up to date
- [ ] Static files are in the `static/` folder
- [ ] No hardcoded credentials in code

### Server Requirements
- [ ] Server/hosting account is ready
- [ ] SSH access confirmed (for VPS)
- [ ] Domain DNS points to server IP
- [ ] Minimum 1GB RAM available
- [ ] Python 3.8+ support confirmed

---

## 🚀 Deployment Steps

### 1️⃣ Server Setup
- [ ] Updated system packages (`apt update && apt upgrade`)
- [ ] Installed Python 3.8+
- [ ] Installed pip and venv
- [ ] Installed nginx
- [ ] Installed poppler-utils
- [ ] Installed supervisor (optional)
- [ ] Configured firewall (allow ports 80, 443, 22)

### 2️⃣ Upload Application
- [ ] Created project directory `/var/www/converter`
- [ ] Uploaded all project files
- [ ] Verified all files are present
- [ ] Set proper file ownership (`www-data:www-data`)

### 3️⃣ Python Environment
- [ ] Created virtual environment
- [ ] Activated virtual environment
- [ ] Installed all dependencies from requirements.txt
- [ ] Installed gunicorn
- [ ] Tested Flask app runs (`python app.py`)

### 4️⃣ Service Configuration
- [ ] Created systemd service file (`/etc/systemd/system/converter.service`)
- [ ] Enabled service (`systemctl enable converter`)
- [ ] Started service (`systemctl start converter`)
- [ ] Verified service is running (`systemctl status converter`)
- [ ] Checked application logs for errors

### 5️⃣ Nginx Configuration
- [ ] Created nginx config (`/etc/nginx/sites-available/sutrhs.in`)
- [ ] Symlinked to sites-enabled
- [ ] Tested nginx config (`nginx -t`)
- [ ] Restarted nginx (`systemctl restart nginx`)
- [ ] Verified nginx is running

### 6️⃣ SSL/HTTPS Setup
- [ ] Installed certbot
- [ ] Obtained SSL certificate
- [ ] Verified HTTPS works
- [ ] Configured auto-renewal
- [ ] Tested certificate renewal (`certbot renew --dry-run`)

---

## 🧪 Testing

### Functionality Tests
- [ ] Homepage loads correctly (http://sutrhs.in)
- [ ] HTTPS works (https://sutrhs.in)
- [ ] Health check endpoint works (`/api/health`)
- [ ] File upload works
- [ ] PDF conversion works
- [ ] Image conversion works
- [ ] Word conversion works
- [ ] PDF merge works
- [ ] PDF compress works
- [ ] PDF rearrange works
- [ ] All tools accessible

### Performance Tests
- [ ] Page loads in < 3 seconds
- [ ] File conversions complete successfully
- [ ] Large files (near 50MB) upload correctly
- [ ] Multiple simultaneous uploads handled

### Security Tests
- [ ] Debug mode is OFF
- [ ] HTTPS redirects working
- [ ] File uploads limited to 50MB
- [ ] Only allowed file types accepted
- [ ] Error messages don't expose sensitive info

---

## 🔧 Post-Deployment

### Configuration
- [ ] Set up log rotation
- [ ] Configure backup schedule
- [ ] Set up monitoring (optional)
- [ ] Configure email alerts (optional)

### Documentation
- [ ] Document server credentials (securely)
- [ ] Document deployment process
- [ ] Create runbook for common issues
- [ ] Update README if needed

### Monitoring
- [ ] Set up uptime monitoring
- [ ] Monitor disk space
- [ ] Monitor CPU/RAM usage
- [ ] Monitor logs for errors

---

## 📊 Health Checks

Run these commands to verify everything is working:

```bash
# Check Flask app
sudo systemctl status converter

# Check Nginx
sudo systemctl status nginx

# Test health endpoint
curl http://localhost:5000/api/health
curl https://sutrhs.in/api/health

# Check logs
sudo journalctl -u converter -n 50
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Check disk space
df -h

# Check memory
free -h

# Check running processes
ps aux | grep gunicorn
```

---

## 🆘 Troubleshooting Checklist

### If Application Won't Start
- [ ] Check service logs: `sudo journalctl -u converter -n 100`
- [ ] Verify Python path in service file
- [ ] Check file permissions
- [ ] Verify all dependencies installed
- [ ] Check port 5000 is not in use

### If Nginx Shows 502
- [ ] Verify Flask app is running
- [ ] Check Gunicorn is bound to 127.0.0.1:5000
- [ ] Verify nginx config proxy_pass is correct
- [ ] Check firewall rules

### If SSL Fails
- [ ] Verify DNS points to server
- [ ] Check port 80 is accessible
- [ ] Verify domain ownership
- [ ] Check certbot logs

### If Conversions Fail
- [ ] Verify poppler-utils installed
- [ ] Check file permissions on upload folder
- [ ] Verify disk space available
- [ ] Check application logs

---

## 🔐 Security Checklist

- [ ] Firewall configured (UFW or iptables)
- [ ] SSH key-based authentication enabled
- [ ] Root login disabled
- [ ] Fail2ban installed (optional)
- [ ] Regular security updates scheduled
- [ ] Backup system configured
- [ ] SSL certificate auto-renewal configured
- [ ] Application runs as non-root user (www-data)

---

## 📈 Optimization Checklist (Optional)

- [ ] Enable Nginx gzip compression
- [ ] Configure browser caching for static files
- [ ] Set up CDN for static assets
- [ ] Enable HTTP/2 in Nginx
- [ ] Optimize Gunicorn worker count
- [ ] Set up Redis for caching (if needed)
- [ ] Configure log rotation
- [ ] Set up automated backups

---

## 🎉 Launch Checklist

### Before Going Live
- [ ] All tests passing
- [ ] SSL certificate valid
- [ ] Backups configured
- [ ] Monitoring in place
- [ ] Documentation complete

### After Going Live
- [ ] Test from multiple devices
- [ ] Test from different networks
- [ ] Monitor logs for 24 hours
- [ ] Test all features again
- [ ] Announce to users (if applicable)

---

## 📝 Maintenance Schedule

### Daily
- [ ] Check application logs
- [ ] Monitor disk space
- [ ] Verify backups running

### Weekly
- [ ] Review error logs
- [ ] Check SSL certificate expiry
- [ ] Test backup restoration
- [ ] Review server resources

### Monthly
- [ ] Update system packages
- [ ] Update Python dependencies
- [ ] Review security advisories
- [ ] Test disaster recovery plan

---

## 📞 Important Contacts

- **Domain Registrar**: _________________
- **Hosting Provider**: _________________
- **Support Email**: _________________
- **DNS Provider**: _________________

---

## 🔗 Important URLs

- **Live Site**: https://sutrhs.in
- **cPanel** (if applicable): https://sutrhs.in:2083
- **Server IP**: _________________
- **SSH**: ssh username@sutrhs.in

---

## ✅ Deployment Complete!

Date Deployed: _______________
Deployed By: _______________
Server Location: _______________
Version: _______________

**Notes:**
_________________________________
_________________________________
_________________________________

---

**Need help?** Refer to `DEPLOYMENT_GUIDE.md` or `QUICK_DEPLOY.md`

