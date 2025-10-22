# Deployment Guide for String Analyzer Service

This guide covers deployment to various platforms.

## 🚀 Deployment Options

### Option 1: Railway (Recommended)

Railway is free-tier friendly and very simple to use.

#### Steps:

1. **Install Railway CLI** (optional):
   ```bash
   npm i -g @railway/cli
   ```

2. **Deploy via GitHub** (easiest):
   - Go to [railway.app](https://railway.app)
   - Sign up/Login with GitHub
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway will auto-detect your Python app
   - Click "Deploy"

3. **Get your URL**:
   - Go to Settings → Generate Domain
   - Your API will be available at: `https://your-app.up.railway.app`

#### Railway Configuration:

No special configuration needed! Railway automatically:
- Detects Python from `requirements.txt`
- Uses `Procfile` to start with Gunicorn
- Sets the PORT environment variable

---

### Option 2: Render

1. **Sign up** at [render.com](https://render.com)

2. **Create a new Web Service**:
   - Connect your GitHub repository
   - Choose "Web Service"
   - Configure:
     - **Name**: string-analyzer-api
     - **Environment**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `gunicorn app:app`
     - **Plan**: Free

3. **Deploy**:
   - Click "Create Web Service"
   - Wait for deployment to complete
   - Your URL: `https://string-analyzer-api.onrender.com`

---

### Option 3: Heroku

1. **Install Heroku CLI**:
   ```bash
   # Download from https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Login**:
   ```bash
   heroku login
   ```

3. **Create app**:
   ```bash
   heroku create your-string-analyzer
   ```

4. **Deploy**:
   ```bash
   git push heroku main
   ```

5. **Open your app**:
   ```bash
   heroku open
   ```

---

### Option 4: AWS Elastic Beanstalk

1. **Install EB CLI**:
   ```bash
   pip install awsebcli
   ```

2. **Initialize**:
   ```bash
   eb init -p python-3.11 string-analyzer
   ```

3. **Create environment**:
   ```bash
   eb create string-analyzer-env
   ```

4. **Deploy**:
   ```bash
   eb deploy
   ```

5. **Open**:
   ```bash
   eb open
   ```

---

### Option 5: Digital Ocean App Platform

1. **Sign up** at [digitalocean.com](https://www.digitalocean.com/products/app-platform)

2. **Create App**:
   - Connect GitHub repository
   - Select branch
   - Configure:
     - **Type**: Web Service
     - **Run Command**: `gunicorn app:app`
     - **HTTP Port**: 8080

3. **Deploy**:
   - Click "Create Resources"
   - Wait for deployment

---

### Option 6: PythonAnywhere (Simple but limited)

1. **Sign up** at [pythonanywhere.com](https://www.pythonanywhere.com)

2. **Upload files**:
   - Use the Files tab to upload your project

3. **Create Web App**:
   - Go to Web tab → Add a new web app
   - Choose Flask
   - Point to your `app.py`

4. **Install dependencies**:
   - Open Bash console
   - Run: `pip install -r requirements.txt`

5. **Reload** and test your app

---

## 🔧 Pre-Deployment Checklist

- [ ] Test all endpoints locally
- [ ] Ensure `requirements.txt` has all dependencies
- [ ] Check `Procfile` exists and is correct
- [ ] Test from different networks (WiFi, mobile data)
- [ ] Verify error responses work correctly
- [ ] Update README with your deployment URL
- [ ] Add proper error handling for production

---

## 🧪 Testing Your Deployed API

After deployment, test your API:

```bash
# Replace YOUR_URL with your actual deployment URL
export API_URL="https://your-app.railway.app"

# Test POST
curl -X POST $API_URL/strings \
  -H "Content-Type: application/json" \
  -d '{"value": "racecar"}'

# Test GET
curl $API_URL/strings/racecar

# Test GET all
curl $API_URL/strings

# Test filter
curl "$API_URL/strings?is_palindrome=true"

# Test natural language
curl "$API_URL/strings/filter-by-natural-language?query=all%20single%20word%20palindromic%20strings"

# Test DELETE
curl -X DELETE $API_URL/strings/racecar
```

---

## 🐛 Common Deployment Issues

### Issue: Application crashes on startup

**Solution**: Check logs for the specific platform
- Railway: Check logs in dashboard
- Heroku: `heroku logs --tail`
- Render: Check logs tab

Common causes:
- Missing dependencies in `requirements.txt`
- Wrong Python version
- Port binding issues (use `0.0.0.0` not `localhost`)

### Issue: 502 Bad Gateway

**Solution**: 
- Ensure your app binds to `0.0.0.0` not `127.0.0.1`
- Check if PORT environment variable is used correctly
- Verify Gunicorn is installed

### Issue: Timeout errors

**Solution**:
- Increase timeout in Gunicorn: `gunicorn --timeout 60 app:app`
- For Railway/Render, this is usually handled automatically

---
