# Deployment Guide

This guide explains how to deploy the Kernel Performance Analyzer web application to various platforms.

## 🚀 Quick Deploy Options

### Option 1: Render (Recommended - Free Tier Available)

1. **Sign up/Login** to [Render](https://render.com)

2. **Create a New Web Service**:
   - Click "New +" → "Web Service"
   - Connect your GitHub repository: `Kishorelin03/kernel-performance-analyzer`
   - Select the repository

3. **Configure the Service**:
   - **Name**: `kernel-performance-analyzer` (or your choice)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT`
   - **Plan**: Free (or choose a paid plan)

4. **Deploy**:
   - Click "Create Web Service"
   - Render will automatically build and deploy your app
   - Your app will be live at: `https://your-app-name.onrender.com`

**Note**: Free tier services spin down after 15 minutes of inactivity. First request may take 30-60 seconds.

---

### Option 2: Railway

1. **Sign up/Login** to [Railway](https://railway.app)

2. **Create New Project**:
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository

3. **Configure**:
   - Railway will auto-detect Python
   - It will use the `railway.json` configuration
   - Start command is already configured

4. **Deploy**:
   - Railway will automatically deploy
   - Your app will be live at: `https://your-app-name.up.railway.app`

**Note**: Railway provides $5 free credit monthly.

---

### Option 3: Heroku

1. **Install Heroku CLI**:
   ```bash
   # macOS
   brew tap heroku/brew && brew install heroku
   
   # Or download from https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Login to Heroku**:
   ```bash
   heroku login
   ```

3. **Create App**:
   ```bash
   heroku create your-app-name
   ```

4. **Deploy**:
   ```bash
   git push heroku main
   ```

5. **Open App**:
   ```bash
   heroku open
   ```

**Note**: Heroku no longer offers a free tier, but has a low-cost hobby plan.

---

### Option 4: PythonAnywhere

1. **Sign up** at [PythonAnywhere](https://www.pythonanywhere.com)

2. **Upload Files**:
   - Go to "Files" tab
   - Upload all project files

3. **Create Web App**:
   - Go to "Web" tab
   - Click "Add a new web app"
   - Choose Python 3.10+
   - Select "Manual configuration"

4. **Configure**:
   - Edit WSGI configuration file
   - Point to your `app.py`
   - Set working directory

5. **Reload**:
   - Click "Reload" button
   - Your app will be live at: `https://yourusername.pythonanywhere.com`

---

### Option 5: DigitalOcean App Platform

1. **Sign up** at [DigitalOcean](https://www.digitalocean.com)

2. **Create App**:
   - Go to "Apps" → "Create App"
   - Connect GitHub repository
   - Select repository and branch

3. **Configure**:
   - **Type**: Web Service
   - **Build Command**: `pip install -r requirements.txt`
   - **Run Command**: `gunicorn app:app --bind 0.0.0.0:$PORT`
   - **Environment**: Python

4. **Deploy**:
   - Click "Create Resources"
   - Your app will be live

---

## 🔧 Local Testing

Before deploying, test locally:

```bash
# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py

# Or with gunicorn (production-like)
gunicorn app:app --bind 0.0.0.0:5000
```

Then visit: `http://localhost:5000`

---

## 📝 Environment Variables

Some platforms may require environment variables. You can set these in your platform's dashboard:

- `PORT`: Usually set automatically by the platform
- `PYTHON_VERSION`: `3.11.0` (optional)

---

## 🐛 Troubleshooting

### Common Issues:

1. **Port Binding Error**:
   - Make sure you're using `$PORT` environment variable
   - Some platforms require `0.0.0.0` instead of `127.0.0.1`

2. **Module Not Found**:
   - Ensure `requirements.txt` includes all dependencies
   - Check that `gunicorn` is in requirements

3. **Static Files Not Loading**:
   - Ensure `templates/` directory is included in deployment
   - Check file paths are relative

4. **GPU Monitoring Not Working**:
   - GPU monitoring requires `nvidia-smi` on the server
   - Most cloud platforms don't have GPUs
   - The app will gracefully handle this (shows "No GPU detected")

---

## 🔒 Security Notes

- The web app exposes system metrics - consider adding authentication for production
- For public deployments, consider rate limiting
- Monitor resource usage to avoid exceeding platform limits

---

## 📚 Additional Resources

- [Render Documentation](https://render.com/docs)
- [Railway Documentation](https://docs.railway.app)
- [Heroku Documentation](https://devcenter.heroku.com)
- [Flask Deployment Guide](https://flask.palletsprojects.com/en/latest/deploying/)

---

## ✅ Post-Deployment Checklist

- [ ] App is accessible via URL
- [ ] Metrics are updating in real-time
- [ ] Logs are being saved
- [ ] Analysis feature works
- [ ] Export feature works
- [ ] Mobile responsive (test on phone)

---

**Need Help?** Open an issue on GitHub or check the platform's documentation.

