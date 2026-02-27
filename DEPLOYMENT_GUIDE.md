# 🚀 Streamlit Cloud Deployment Guide

## ✅ Pre-Deployment Checklist

All changes have been made! Here's what was done:

- ✅ Excel SOT moved to `data/` folder
- ✅ File paths updated to relative paths
- ✅ `.gitignore` created (excludes database, uploaded files)
- ✅ `.streamlit/config.toml` created (DoorDash theme)
- ✅ All tests passing locally

---

## 📦 Step 1: Prepare GitHub Repository (5 minutes)

### Option A: Create New Repository on GitHub.com

1. **Go to GitHub**: https://github.com
2. **Click "New repository"** (green button, top right)
3. **Fill in details:**
   - Repository name: `green-pipe-p0-assessment` (or your choice)
   - Description: `P0 Attribute Coverage Assessment Tool for Green Pipeline`
   - **Choose:** ✅ Private (recommended) or Public
   - **Do NOT** initialize with README, .gitignore, or license
4. **Click "Create repository"**

You'll see a page with commands. Keep this open.

---

## 💻 Step 2: Push Code to GitHub (5 minutes)

Open Terminal and run these commands:

```bash
# Navigate to your project
cd "/Users/mac.vanrenterghem/Desktop/GP Asessments /merchant-quality-assessment"

# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: P0 Assessment Tool ready for deployment"

# Add your GitHub repository as remote
# REPLACE with YOUR repository URL from GitHub
git remote add origin https://github.com/YOUR-USERNAME/green-pipe-p0-assessment.git

# Push to GitHub
git branch -M main
git push -u origin main
```

**Important:** Replace `YOUR-USERNAME/green-pipe-p0-assessment` with your actual GitHub repository URL!

### ✅ Verify Upload

Go to your GitHub repository page - you should see all your files!

**What should be there:**
- ✅ `app.py`
- ✅ `pages/` folder
- ✅ `utils/` folder
- ✅ `data/Green Pipe Attribute SOT.xlsx`
- ✅ `.gitignore`
- ✅ `.streamlit/` folder

**What should NOT be there:**
- ❌ `venv/` folder
- ❌ `data/assessments.db`
- ❌ `__pycache__/`

---

## ☁️ Step 3: Deploy to Streamlit Cloud (5 minutes)

### 3.1 Sign Up for Streamlit Cloud

1. **Go to**: https://streamlit.io/cloud
2. **Click "Sign up"**
3. **Sign in with GitHub** (easiest option)
4. **Authorize Streamlit** to access your GitHub repositories

### 3.2 Deploy Your App

1. **Click "New app"** (big button on dashboard)

2. **Fill in deployment settings:**

   ```
   Repository: YOUR-USERNAME/green-pipe-p0-assessment
   Branch: main
   Main file path: app.py
   ```

3. **Advanced settings** (click dropdown):
   - Python version: `3.9` (or `3.10`, `3.11` - all work)
   - Keep other defaults

4. **Click "Deploy!"**

### 3.3 Wait for Deployment

You'll see a deployment log showing:
```
Building...
Installing dependencies from requirements.txt...
Starting app...
```

**Takes 2-3 minutes.** ☕

### 3.4 Get Your Link

When done, you'll see:
```
✅ Your app is live at: https://YOUR-APP-NAME.streamlit.app
```

**Copy this link!** This is what you'll share with your team.

---

## 🧪 Step 4: Test Your Deployed App (5 minutes)

### 4.1 Open Your App

Click the link or open: `https://YOUR-APP-NAME.streamlit.app`

### 4.2 Run a Test Assessment

1. **Navigate to "New Assessment"**
2. **Step 1:** Enter test merchant info
3. **Step 2:** Upload your test CSV (`test_merchant_data.csv`)
4. **Step 3:** Select "Bakery"
5. **Step 4:** Map P0 attributes
6. **Step 5:** View results

**What to verify:**
- ✅ App loads without errors
- ✅ All 5 steps work
- ✅ Excel SOT loads (23 categories show)
- ✅ P0 mapping interface works
- ✅ Results display correctly
- ✅ JSON/CSV download works

### 4.3 Test Session Behavior

1. **Open app in browser** → Run assessment → See results
2. **Close browser tab**
3. **Open app again** → Should be fresh/empty (no previous data)
4. ✅ **Confirms session-only behavior**

---

## 🎉 Step 5: Share With Your Team

### Your Link

```
https://YOUR-APP-NAME.streamlit.app
```

### Email Template

```
Subject: P0 Assessment Tool - Now Live!

Hi team,

The P0 Attribute Coverage Assessment tool is now live and ready to use:

🔗 https://YOUR-APP-NAME.streamlit.app

How to use:
1. Click the link
2. Navigate to "New Assessment"
3. Follow the 5-step workflow
4. Download your P0 coverage report

The tool helps you:
✅ Select product category
✅ Map P0 attributes to merchant columns
✅ Get instant pass/fail feedback
✅ Download JSON/CSV reports

Each session is independent - your results auto-clear when you close the browser.

Questions? Let me know!
```

---

## 🔄 Making Updates (Ongoing)

### When You Want to Change Something:

1. **Make changes locally**
   ```bash
   # Edit files, test locally
   streamlit run app.py
   ```

2. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Update: description of changes"
   git push
   ```

3. **Streamlit auto-deploys** (2-3 minutes)
   - Watch deployment on Streamlit Cloud dashboard
   - App updates automatically

4. **Users see changes** immediately on next page load

---

## 🔧 Troubleshooting

### "Module not found" error

**Problem:** Missing dependency

**Fix:**
1. Check `requirements.txt` has all dependencies
2. Push updated `requirements.txt` to GitHub
3. Streamlit will reinstall

### "File not found: Green Pipe Attribute SOT.xlsx"

**Problem:** Excel file not in GitHub repo

**Fix:**
1. Verify file is in `data/` folder
2. Check `.gitignore` doesn't exclude it (should have `!data/Green Pipe Attribute SOT.xlsx`)
3. Re-add and push:
   ```bash
   git add data/Green\ Pipe\ Attribute\ SOT.xlsx
   git commit -m "Add SOT file"
   git push
   ```

### App is slow / timing out

**Problem:** File too large or hitting resource limits

**Fix:**
1. Check file sizes (Excel should be ~1MB, fine)
2. Limit uploaded CSV to reasonable size (<100MB)
3. If persistent, contact Streamlit support

### "Cannot connect to database"

**Problem:** Database path issue

**Fix:**
- This shouldn't happen - database creates automatically
- If it does, check logs in Streamlit Cloud dashboard
- Verify `config.py` has correct paths

### App shows old version after push

**Problem:** Cache or deployment didn't trigger

**Fix:**
1. Go to Streamlit Cloud dashboard
2. Click "⋮" menu → "Reboot app"
3. Or push a small change to trigger rebuild

---

## 📊 Monitoring Usage

### In Streamlit Cloud Dashboard

You can see:
- App status (online/offline)
- Resource usage (RAM, CPU)
- Logs (errors, warnings)
- Analytics (visits, if enabled)

### Logs

Click "Manage app" → "Logs" to see:
- App startup messages
- Any errors users encounter
- Helpful for debugging

---

## 🔒 Access Control (Optional)

If you want to restrict access later:

### Option 1: Email Domain Restriction

1. Go to app settings in Streamlit Cloud
2. Enable "Email authentication"
3. Add allowed domain: `doordash.com`
4. Now only `@doordash.com` emails can access

### Option 2: Make Repository Private

1. Go to GitHub repository settings
2. Scroll to "Danger Zone"
3. Click "Change visibility" → "Make private"
4. Streamlit Cloud still works!

---

## 💰 Cost

**Current Setup: FREE** ✅

- 1 app: ✅ Free tier includes 1 app
- ~10 assessments/month: ✅ Well within limits
- 1 user at a time: ✅ No concurrency issues
- Private repo: ✅ Free tier supports private repos

**If you need more later:**
- Streamlit Cloud Pro: $20/month (unlimited apps, more resources)

---

## 📚 Additional Resources

- **Streamlit Docs:** https://docs.streamlit.io/streamlit-community-cloud
- **GitHub Basics:** https://guides.github.com/activities/hello-world/
- **Your App Dashboard:** https://share.streamlit.io/

---

## ✅ Success Checklist

- [ ] Code pushed to GitHub
- [ ] App deployed to Streamlit Cloud
- [ ] Test assessment completed successfully
- [ ] Link shared with team
- [ ] Team members tested successfully

---

## 🆘 Need Help?

If you encounter issues:

1. **Check logs** in Streamlit Cloud dashboard
2. **Test locally first** - does it work on your machine?
3. **Review error messages** - often point to the issue
4. **Ask me!** - I can help troubleshoot

**Your deployment is ready to go! 🚀**
