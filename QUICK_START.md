# ⚡ Quick Start Guide

Get the Taekwondo Video Analysis System running in 5 minutes!

## 🎯 Prerequisites Check

Before starting, ensure you have:
- ✅ Python 3.8+ installed (`python --version`)
- ✅ Node.js 16+ installed (`node --version`)
- ✅ npm installed (`npm --version`)

If not installed, see [SETUP_GUIDE.md](SETUP_GUIDE.md) for installation instructions.

## 🚀 Quick Setup (5 Minutes)

### Step 1: Backend Setup (2 minutes)

```bash
# Navigate to backend
cd backend

# Create and activate virtual environment
python -m venv venv
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

# Install dependencies (this takes ~2 minutes)
pip install -r requirements.txt

# Copy environment file
copy .env.example .env  # Windows
# cp .env.example .env  # macOS/Linux
```

### Step 2: Frontend Setup (2 minutes)

Open a **new terminal** and:

```bash
# Navigate to frontend
cd frontend

# Install dependencies (this takes ~2 minutes)
npm install
```

### Step 3: Run the Application (1 minute)

**Terminal 1 (Backend):**
```bash
cd backend
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux
python main.py
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm run dev
```

### Step 4: Access the App

Open your browser and visit: **http://localhost:5173**

🎉 **You're ready!** Upload a video and start analyzing!

## 🎬 First Test

1. Record a short video (10-30 seconds) of any Taekwondo technique
2. Upload it via drag-and-drop or click to browse
3. Click "Analyze Video"
4. Watch the processing stages
5. View your annotated video with scores!

## 📚 Next Steps

- Read [README.md](README.md) for full features
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for system details
- Customize thresholds in `backend/thresholds.json`

## ⚠️ Common Issues

**Issue**: Python/Node not found
- **Solution**: Install from [python.org](https://python.org) or [nodejs.org](https://nodejs.org)

**Issue**: Port already in use
- **Solution**: Change port in `.env` (backend) or `vite.config.js` (frontend)

**Issue**: Dependencies fail to install
- **Solution**: Update pip (`pip install --upgrade pip`) or npm (`npm install -g npm@latest`)

## 🆘 Need Help?

See detailed setup: [SETUP_GUIDE.md](SETUP_GUIDE.md)

---

**That's it! Happy analyzing! 🥋**
