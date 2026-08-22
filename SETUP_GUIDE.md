# 📖 Complete Setup Guide

Step-by-step guide to get the Taekwondo Video Analysis System running on your machine.

## 📋 Table of Contents

1. [System Requirements](#system-requirements)
2. [Installing Python](#installing-python)
3. [Installing Node.js](#installing-nodejs)
4. [Setting Up the Backend](#setting-up-the-backend)
5. [Setting Up the Frontend](#setting-up-the-frontend)
6. [Running the Application](#running-the-application)
7. [Verifying the Setup](#verifying-the-setup)
8. [Common Issues](#common-issues)

## 🖥️ System Requirements

### Minimum Requirements
- **OS**: Windows 10/11, macOS 10.14+, or Linux
- **RAM**: 4GB (8GB recommended)
- **Disk Space**: 2GB free space
- **CPU**: Multi-core processor (4+ cores recommended)
- **Internet**: Required for initial setup

### Software Requirements
- Python 3.8 or higher
- Node.js 16 or higher
- npm 7 or higher
- Git (optional, for cloning repository)

## 🐍 Installing Python

### Windows

1. **Download Python**
   - Visit: https://www.python.org/downloads/
   - Download Python 3.8 or higher (3.11 recommended)

2. **Install Python**
   - Run the installer
   - **IMPORTANT**: Check ✅ "Add Python to PATH"
   - Click "Install Now"
   - Wait for installation to complete

3. **Verify Installation**
   ```powershell
   python --version
   # Should show: Python 3.x.x
   
   pip --version
   # Should show: pip 23.x.x
   ```

### macOS

```bash
# Using Homebrew (recommended)
brew install python@3.11

# Verify
python3 --version
pip3 --version
```

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install python3.11 python3-pip python3-venv

# Verify
python3 --version
pip3 --version
```

## 📦 Installing Node.js

### Windows

1. **Download Node.js**
   - Visit: https://nodejs.org/
   - Download LTS version (18.x or 20.x recommended)

2. **Install Node.js**
   - Run the installer
   - Accept all defaults
   - Wait for installation to complete

3. **Verify Installation**
   ```powershell
   node --version
   # Should show: v18.x.x or v20.x.x
   
   npm --version
   # Should show: 9.x.x or 10.x.x
   ```

### macOS

```bash
# Using Homebrew
brew install node

# Verify
node --version
npm --version
```

### Linux (Ubuntu/Debian)

```bash
# Using NodeSource repository
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# Verify
node --version
npm --version
```

## 🔧 Setting Up the Backend

### Step 1: Navigate to Backend Directory

```bash
cd backend
```

### Step 2: Create Virtual Environment

**Windows:**
```powershell
python -m venv venv
```

**macOS/Linux:**
```bash
python3 -m venv venv
```

### Step 3: Activate Virtual Environment

**Windows PowerShell:**
```powershell
.\venv\Scripts\activate
```

**Windows Command Prompt:**
```cmd
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

You should see `(venv)` prefix in your terminal.

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- FastAPI
- Uvicorn
- MediaPipe
- OpenCV
- NumPy
- And other dependencies

**Note**: Installation may take 5-10 minutes depending on your internet speed.

### Step 5: Create Environment File (Optional)

```bash
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env
```

Edit `.env` if you want to customize settings.

### Step 6: Verify Backend Setup

```bash
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Open browser and visit: http://localhost:8000/health

You should see:
```json
{
  "status": "healthy",
  "upload_folder": "...",
  "results_folder": "..."
}
```

Press `Ctrl+C` to stop the server.

## ⚛️ Setting Up the Frontend

### Step 1: Navigate to Frontend Directory

Open a **new terminal window** and:

```bash
cd frontend
```

### Step 2: Install Dependencies

```bash
npm install
```

This will install:
- React
- Vite
- Axios
- And other dependencies

**Note**: Installation may take 3-5 minutes.

### Step 3: Verify Frontend Setup

```bash
npm run dev
```

You should see:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

Open browser and visit: http://localhost:5173

You should see the Taekwondo Video Analysis interface.

Press `Ctrl+C` to stop the server.

## 🚀 Running the Application

You need **two terminal windows** running simultaneously:

### Terminal 1: Backend

```bash
cd backend

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Run backend
python main.py
```

Keep this terminal running.

### Terminal 2: Frontend

```bash
cd frontend

# Run frontend
npm run dev
```

Keep this terminal running.

### Access the Application

Open your browser and visit: **http://localhost:5173**

## ✅ Verifying the Setup

### 1. Check Backend API

Visit: http://localhost:8000/docs

You should see the FastAPI interactive documentation (Swagger UI).

### 2. Test File Upload

1. Go to http://localhost:5173
2. Upload a short video (any video, doesn't need to be Taekwondo for testing)
3. Click "Analyze Video"
4. You should see the processing status

### 3. Check Processing

If you have a Taekwondo video:
1. Upload it
2. Wait for processing (may take 2-5 minutes)
3. View the results with annotated video

## 🐛 Common Issues

### Issue 1: Python not found

**Error**: `python: command not found`

**Solution**:
- Windows: Reinstall Python with "Add to PATH" checked
- macOS/Linux: Use `python3` instead of `python`

### Issue 2: pip not found

**Error**: `pip: command not found`

**Solution**:
```bash
# Windows
python -m pip --version

# macOS/Linux
python3 -m pip --version
```

### Issue 3: Virtual environment activation fails

**Windows Error**: "execution of scripts is disabled"

**Solution**:
```powershell
# Run PowerShell as Administrator
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue 4: MediaPipe installation fails

**Error**: Building wheel for mediapipe failed

**Solution**:
```bash
# Update pip first
pip install --upgrade pip setuptools wheel

# Try installing again
pip install -r requirements.txt
```

### Issue 5: Port already in use

**Error**: Address already in use (8000 or 5173)

**Solution**:

For backend:
```bash
# Use different port
uvicorn main:app --port 8001
```

For frontend, edit `vite.config.js`:
```javascript
server: {
  port: 5174,  // Change port
}
```

### Issue 6: CORS errors in browser

**Solution**: Make sure backend is running and CORS is configured in `backend/main.py`.

### Issue 7: npm install fails

**Solution**:
```bash
# Clear cache
npm cache clean --force

# Delete node_modules and package-lock.json
rm -rf node_modules package-lock.json

# Install again
npm install
```

### Issue 8: Video processing fails

**Check**:
1. Video format is supported (MP4, AVI, MOV, MKV)
2. Video file is not corrupted
3. File size < 500MB
4. Check backend logs for specific errors

## 📊 System Resource Usage

During video processing:
- **CPU**: 50-100% (multi-threaded)
- **RAM**: 1-3GB depending on video size
- **Disk I/O**: Moderate

Processing time estimates:
- 30 second video: ~1-2 minutes
- 1 minute video: ~2-4 minutes
- 5 minute video: ~10-20 minutes

## 🎓 Next Steps

After successful setup:

1. **Try with a sample video**
   - Record a short Taekwondo technique video
   - Upload and analyze
   - Review the feedback

2. **Explore the API**
   - Visit http://localhost:8000/docs
   - Try different endpoints
   - Understand the data flow

3. **Customize thresholds**
   - Edit `backend/thresholds.json`
   - Adjust scoring criteria
   - Restart backend to apply changes

4. **Read the documentation**
   - Check `README.md` for features
   - Review code comments
   - Understand the architecture

## 🆘 Getting Help

If you encounter issues not covered here:

1. **Check logs**
   - Backend: Look at terminal output
   - Frontend: Check browser console (F12)

2. **Verify setup**
   - Python version: `python --version`
   - Node version: `node --version`
   - All dependencies installed

3. **Common fixes**
   - Restart both backend and frontend
   - Clear browser cache
   - Reinstall dependencies

## 🎉 Success!

If you can upload a video and see the processing stages, congratulations! Your setup is complete.

Enjoy analyzing your Taekwondo techniques! 🥋
