# Deployment Guide

## Option 1: Streamlit Community Cloud (Free, Recommended)

### Prerequisites
- GitHub account
- Your code in a GitHub repository

### Steps

1. **Push code to GitHub**
```powershell
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

2. **Deploy on Streamlit Cloud**
   - Go to https://share.streamlit.io/
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Set main file: `app.py`
   - Click "Deploy"

3. **Important: Add data files**
   - Make sure `hospital_data.csv` and `dashboard_results.json` are in the repo
   - Or run `extract_results.py` as part of deployment

**Your app will be live at:** `https://YOUR_USERNAME-YOUR_REPO.streamlit.app`

---

## Option 2: Render (Free Tier)

### Prerequisites
- GitHub account with your code pushed

### Steps

1. **Create `start.sh`** (already included below)

2. **Deploy on Render**
   - Go to https://render.com
   - Sign in with GitHub
   - Click "New +" → "Web Service"
   - Connect your repository
   - Set:
     - Name: your-app-name
     - Build Command: `pip install -r requirements.txt && python extract_results.py`
     - Start Command: `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0`
   - Click "Create Web Service"

**Your app will be live at:** `https://your-app-name.onrender.com`

---

## Option 3: Heroku

### Prerequisites
- Heroku account
- Heroku CLI installed

### Steps

1. **Create `Procfile`** (already included below)

2. **Deploy**
```powershell
heroku login
heroku create your-app-name
git push heroku main
heroku open
```

---

## Option 4: Local Network Deployment

### Run on local network (accessible to other devices on same WiFi)

```powershell
streamlit run app.py --server.address=0.0.0.0 --server.port=8501
```

Access from other devices: `http://YOUR_LOCAL_IP:8501`

Find your IP:
```powershell
ipconfig
```
(Look for IPv4 Address)

---

## Files Needed for Deployment

Make sure these files are included:
- `app.py` (main dashboard)
- `extract_results.py` (data processing)
- `requirements.txt` (dependencies)
- `hospital_data.csv` (source data)
- `dashboard_results.json` (results - or generate during deployment)
- `.streamlit/config.toml` (optional styling)

---

## Troubleshooting

**Issue:** App crashes on startup
- Check that `dashboard_results.json` exists
- Run `python extract_results.py` before starting the app

**Issue:** Missing modules
- Verify all packages in `requirements.txt`
- Some platforms need: `pip install --upgrade pip`

**Issue:** Port already in use
- Change port: `streamlit run app.py --server.port=8502`
