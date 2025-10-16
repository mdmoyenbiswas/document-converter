# 🚀 FINAL DEPLOYMENT STEPS FOR sutrhs.in

## ✅ Your Account Details (CONFIRMED)
```
Domain: sutrhs.in
Username: u578310802
IP: 91.108.107.19
SSH Port: 65002
```

---

## 📋 STEP-BY-STEP GUIDE

### **STEP 1: Upload All Files** ⬆️

Upload these files to: `/home/u578310802/public_html/converter/`

**Required files:**
```
✅ .htaccess               (Updated with your username)
✅ passenger_wsgi.py       (Python entry point)
✅ app.py                  (Main application)
✅ converters.py           (Conversion functions)
✅ requirements.txt        (Dependencies)
✅ wsgi.py                 (Alternative entry point)
✅ static/                 (Folder with all frontend files)
    ├── index.html
    ├── script.js
    ├── tools.js
    └── style.css
```

**How to upload:**
1. In cPanel, go to **File Manager**
2. Navigate to: `public_html/converter/`
3. Click **Upload** button
4. Select and upload all files from `C:\xampp\htdocs\Converter\`

---

### **STEP 2: Setup Python Application** 🐍

1. **Go back to cPanel main page**

2. **Find "Setup Python App"** (under Software section)
   - If you can't find it, search for "Python" in the search box

3. **Click "Create Application"**

4. **Fill in these EXACT settings:**
   ```
   Python Version: 3.8 or higher (select highest available)
   
   Application Root: /home/u578310802/public_html/converter
   
   Application URL: /converter
   (Or leave blank for root domain)
   
   Application Startup File: passenger_wsgi.py
   
   Application Entry Point: application
   ```

5. **Click "Create"**

6. **Copy the command** shown (it will look like):
   ```bash
   source /home/u578310802/virtualenv/public_html_converter/3.11/bin/activate
   ```

---

### **STEP 3: Install Dependencies** 📦

**Option A: Using cPanel Terminal** (Recommended)

1. In cPanel, find and click **"Terminal"** (under Advanced)

2. **Run these commands one by one:**

   ```bash
   # Activate virtual environment (use the command from Python App page)
   source /home/u578310802/virtualenv/public_html_converter/3.11/bin/activate
   
   # Navigate to your application
   cd /home/u578310802/public_html/converter
   
   # Upgrade pip
   pip install --upgrade pip
   
   # Install all dependencies
   pip install -r requirements.txt
   
   # Verify Flask is installed
   python -c "import flask; print('Flask version:', flask.__version__)"
   ```

3. **Wait for installation to complete** (may take 2-5 minutes)

**Option B: Using SSH** (If Terminal doesn't work)

1. Download **PuTTY** from: https://www.putty.org/

2. **Configure PuTTY:**
   - Host Name: `91.108.107.19`
   - Port: `65002`
   - Click "Open"

3. **Login with:**
   - Username: `u578310802`
   - Password: (your cPanel password)

4. **Run the same commands** as Option A above

---

### **STEP 4: Check File Permissions** 🔐

In cPanel **File Manager**:

1. Navigate to: `public_html/converter/`

2. **Set permissions:**
   - Right-click `converter` folder → Permissions → Set to **755**
   - Right-click `app.py` → Permissions → Set to **644**
   - Right-click `converters.py` → Permissions → Set to **644**
   - Right-click `static` folder → Permissions → Set to **755**

---

### **STEP 5: Restart Application** 🔄

1. Go to **"Setup Python App"** in cPanel

2. Find your application in the list

3. Click the **"Restart"** button (circular arrow icon)

**OR** in Terminal:
```bash
cd /home/u578310802/public_html/converter
mkdir -p tmp
touch tmp/restart.txt
```

---

### **STEP 6: Test Your Website!** 🧪

Visit these URLs to test:

1. **Main site:**
   ```
   https://sutrhs.in/converter/
   ```

2. **Health check:**
   ```
   https://sutrhs.in/converter/api/health
   ```
   Should return: `{"status":"ok"}`

3. **Static files:**
   ```
   https://sutrhs.in/converter/static/index.html
   ```

---

## 🆘 TROUBLESHOOTING

### **Problem: 500 Internal Server Error**

**Solution:**
```bash
# In Terminal, check error logs
cd /home/u578310802/public_html/converter
cat logs/error.log
```

**Common fixes:**
- Make sure all files are uploaded
- Verify Python version in .htaccess matches what you selected
- Check file permissions (755 for folders, 644 for files)

---

### **Problem: 404 Not Found**

**Solution:**
- Check files are in: `/home/u578310802/public_html/converter/`
- Verify Application URL is set to `/converter`
- Check .htaccess file is uploaded

---

### **Problem: Module not found errors**

**Solution:**
```bash
# Reinstall dependencies
source /home/u578310802/virtualenv/public_html_converter/3.11/bin/activate
cd /home/u578310802/public_html/converter
pip install -r requirements.txt
```

---

### **Problem: Can't find "Setup Python App"**

**Possible reasons:**
1. Your hosting plan doesn't support Python
2. It might be called "Python Selector" or "Application Manager"
3. Contact hosting support

**Contact Support Template:**
```
Subject: Enable Python Flask Application Support

Hi,

I need to run a Python Flask application on my account (u578310802) 
for domain sutrhs.in.

Could you please:
1. Enable Python 3.8+ support
2. Enable Passenger/WSGI support
3. Install poppler-utils system package (for PDF processing)

Application location: /home/u578310802/public_html/converter/
Entry point: passenger_wsgi.py

Thank you!
```

---

## ✅ FINAL CHECKLIST

- [ ] All files uploaded to `/home/u578310802/public_html/converter/`
- [ ] Python Application created in cPanel
- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] File permissions set correctly
- [ ] Application restarted
- [ ] Tested https://sutrhs.in/converter/
- [ ] Health check returns OK

---

## 🎉 SUCCESS!

If all steps are complete and the site loads, **congratulations!** 

Your Document Converter is now live at:
**https://sutrhs.in/converter/**

---

## 📞 Need Help?

If you get stuck:
1. Check error logs in cPanel
2. Verify all files are uploaded
3. Make sure Python App is created and running
4. Check that dependencies are installed
5. Contact your hosting support if needed

---

**Good luck with your deployment!** 🚀

