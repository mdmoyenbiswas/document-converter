# 🚀 cPanel Setup Steps for sutrhs.in

## ✅ Step 1: Verify File Upload

Your files should be in: `/public_html/converter/` or `/home/username/public_html/converter/`

**Check that these files are present:**
```
converter/
├── app.py
├── converters.py
├── requirements.txt
├── wsgi.py
├── static/
│   ├── index.html
│   ├── script.js
│   ├── tools.js
│   └── style.css
└── (other config files)
```

---

## 🔧 Step 2: Setup Python Application in cPanel

### **Option A: If you have "Setup Python App" in cPanel**

1. **Login to cPanel**: https://sutrhs.in:2083 or https://sutrhs.in/cpanel

2. **Find "Setup Python App"** or "Python Selector"
   - Look in the Software section
   - Might also be called "Python Application" or "Application Manager"

3. **Click "Create Application"**

4. **Fill in these settings:**
   ```
   Python Version: 3.8 or higher (choose latest available)
   
   Application Root: /home/yourusername/public_html/converter
   (Replace 'yourusername' with your actual cPanel username)
   
   Application URL: /converter
   (Or leave blank if you want it at root domain)
   
   Application Startup File: app.py
   
   Application Entry Point: app
   
   Passenger Log File: (leave default)
   ```

5. **Click "Create"**

6. **Install Dependencies:**
   - After creating, you'll see a command to enter virtual environment
   - Copy the command (looks like: `source /home/username/virtualenv/converter/3.x/bin/activate`)
   - Click on "Terminal" or "SSH Access" in cPanel
   - Paste the command and press Enter
   - Then run:
     ```bash
     cd /home/yourusername/public_html/converter
     pip install -r requirements.txt
     ```

7. **Install System Dependencies (poppler):**
   - In terminal, run:
     ```bash
     pip install pdf2image
     ```
   - Note: If poppler is not available on shared hosting, some PDF to image conversions may not work

8. **Click "Restart"** in Python App settings

9. **Test:** Visit https://sutrhs.in/converter (or https://sutrhs.in if root)

---

### **Option B: If you DON'T have "Setup Python App"**

Your hosting might not support Python applications. Options:

1. **Contact your hosting provider** and ask:
   - "Does my hosting plan support Python Flask applications?"
   - "How do I deploy a Python web application?"
   - Request they install Python 3.8+ and enable WSGI

2. **OR Upgrade to VPS hosting** - More control and better for Python apps

---

## 🔧 Step 3: Configure .htaccess (if needed)

Create or edit `.htaccess` in `/public_html/converter/`:

```apache
<IfModule mod_rewrite.c>
    RewriteEngine On
    RewriteBase /converter/
    RewriteRule ^$ http://127.0.0.1:5000/ [P,L]
    RewriteCond %{REQUEST_FILENAME} !-f
    RewriteCond %{REQUEST_FILENAME} !-d
    RewriteRule ^(.*)$ http://127.0.0.1:5000/$1 [P,L]
</IfModule>
```

**OR** if using Passenger (cPanel Python):

```apache
PassengerEnabled On
PassengerAppRoot /home/yourusername/public_html/converter
```

---

## 🔧 Step 4: Set File Permissions

In cPanel File Manager:

1. Select the `converter` folder
2. Click "Permissions" or "Change Permissions"
3. Set folder permissions to **755**
4. Select `app.py` and set to **644**
5. Select `converters.py` and set to **644**

---

## ✅ Step 5: Test Your Application

### **Test URLs:**

1. **Homepage:** 
   - https://sutrhs.in/converter/
   - OR https://sutrhs.in/ (if configured at root)

2. **Health Check:**
   - https://sutrhs.in/converter/api/health
   - Should return: `{"status":"ok"}`

3. **Static Files:**
   - https://sutrhs.in/converter/static/index.html

---

## 🐛 Troubleshooting

### **Issue: 500 Internal Server Error**

**Solution 1: Check Error Logs**
- In cPanel → "Errors" or "Error Log"
- Look for Python errors
- Common issues:
  - Missing dependencies
  - Wrong file paths
  - Permission errors

**Solution 2: Check Application Logs**
- In Python App settings → View Application Logs
- Look for import errors or missing modules

**Solution 3: Verify Python Version**
- Make sure Python 3.8+ is selected
- Some hosting requires specific Python versions

---

### **Issue: 404 Not Found**

**Solution 1: Check Application URL**
- Make sure you're accessing the correct URL
- If set to `/converter`, use: https://sutrhs.in/converter/

**Solution 2: Check .htaccess**
- Verify RewriteBase matches your URL
- Make sure mod_rewrite is enabled

---

### **Issue: Static Files Not Loading**

**Solution 1: Check File Paths**
- In cPanel File Manager, verify `static/` folder exists
- Verify files are inside: index.html, script.js, style.css, tools.js

**Solution 2: Check Permissions**
- static folder: 755
- Files inside: 644

---

### **Issue: "Module not found" errors**

**Solution: Reinstall Dependencies**
```bash
# In cPanel Terminal
source /home/yourusername/virtualenv/converter/3.x/bin/activate
cd /home/yourusername/public_html/converter
pip install --upgrade pip
pip install -r requirements.txt
```

---

### **Issue: PDF conversions failing**

**Reason:** Shared hosting may not have poppler-utils installed

**Solution:**
- Contact hosting support to install poppler-utils
- OR upgrade to VPS where you have full control
- Some features (PDF to image) may not work on shared hosting

---

## 📞 Get Help from Hosting Support

**Email/ticket template:**

```
Subject: Help setting up Python Flask application

Hi,

I need help deploying a Python Flask application on my hosting account for sutrhs.in.

I have uploaded my files to: /public_html/converter/

Requirements:
- Python 3.8 or higher
- pip (Python package manager)
- WSGI support (Gunicorn or Passenger)
- System package: poppler-utils (for PDF processing)

Could you please:
1. Confirm Python is available on my hosting plan
2. Help me set up the Python application
3. Install required system packages (poppler-utils)
4. Enable WSGI/Passenger for my domain

My application files:
- Entry point: app.py
- Framework: Flask
- Dependencies: requirements.txt

Thank you!
```

---

## 🎯 Quick Command Reference

### **If you have SSH/Terminal access:**

```bash
# Navigate to your app
cd /home/yourusername/public_html/converter

# Activate virtual environment
source /home/yourusername/virtualenv/converter/3.x/bin/activate

# Install dependencies
pip install -r requirements.txt

# Check Python version
python --version

# Test if Flask is installed
python -c "import flask; print(flask.__version__)"

# Restart application (if using Passenger)
touch tmp/restart.txt

# View recent logs
tail -f logs/error.log
```

---

## 🔄 Alternative: If cPanel Doesn't Support Python

### **Option 1: Use VPS Hosting Instead**
- More control
- Better for Python apps
- Follow `QUICK_DEPLOY.md` guide

### **Option 2: Use PythonAnywhere (Free Option)**
1. Create account at pythonanywhere.com
2. Upload your files
3. Configure web app
4. Point sutrhs.in to PythonAnywhere CNAME

### **Option 3: Cloud Hosting**
- DigitalOcean App Platform
- Heroku
- AWS Lightsail
- Google Cloud Run

---

## ✅ Success Checklist

- [ ] Files uploaded to correct directory
- [ ] Python application created in cPanel
- [ ] Dependencies installed (requirements.txt)
- [ ] Application started/restarted
- [ ] Homepage loads successfully
- [ ] Health check returns OK
- [ ] Can upload and convert files
- [ ] No errors in logs

---

## 📞 Need More Help?

1. **Check cPanel documentation** for your specific hosting provider
2. **Contact hosting support** - they can help with Python setup
3. **Check error logs** in cPanel for specific error messages
4. **Consider VPS** if shared hosting doesn't support Python well

---

**Good luck with your deployment!** 🚀

