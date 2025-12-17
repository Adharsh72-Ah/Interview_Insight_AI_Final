# 🚀 Backend Setup Guide - Interview Insight AI

This guide provides step-by-step instructions to set up and run the FastAPI backend server. All commands listed here are tested and working.

## 📋 Prerequisites

- **Python 3.10+** installed on your system
- **Git** (for cloning the repository)
- **Windows PowerShell** (for Windows users)

## 🛠️ Setup Instructions

### Step 1: Navigate to Backend Directory

```powershell
cd D:\Adharsh\Projects\interview-insight-ai\backend
```

### Step 2: Create Virtual Environment

Create a new Python virtual environment to isolate dependencies:

```powershell
python -m venv venv_new
```

### Step 3: Activate Virtual Environment

```powershell
.\venv_new\Scripts\Activate.ps1
```

**Note:** You should see `(venv_new)` in your terminal prompt, indicating the virtual environment is active.

### Step 4: Upgrade pip (Recommended)

```powershell
python -m pip install --upgrade pip
```

### Step 5: Install Core Dependencies

Install the essential FastAPI and server dependencies:

```powershell
pip install fastapi uvicorn python-dotenv
```

### Step 6: Install Additional Required Packages

Install database and utility dependencies:

```powershell
pip install pydantic-settings sqlalchemy python-multipart aiofiles
```

### Step 7: Install Authentication Dependencies

Install packages needed for user authentication:

```powershell
pip install email-validator python-jose passlib bcrypt
```

### Step 8: Run the Backend Server

Start the FastAPI development server with auto-reload:

```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## ✅ Verification

If setup is successful, you should see:

```
INFO:     Will watch for changes in these directories: ['D:\\Adharsh\\Projects\\interview-insight-ai\\backend']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [XXXX] using StatReload
INFO:     Started server process [XXXX]
INFO:     Waiting for application startup.
🚀 Starting Interview Insight AI v1.0.0
✓ Database tables created successfully
✓ Database initialized
INFO:     Application startup complete.
```

## 🌐 Access Your Application

Once running, you can access:

- **Main API**: http://localhost:8000
- **API Documentation (Swagger UI)**: http://localhost:8000/api/docs
- **Alternative Documentation (ReDoc)**: http://localhost:8000/api/redoc

## 🔄 One-Command Setup (For Future Use)

After initial setup, you can start the server with one command:

```powershell
cd D:\Adharsh\Projects\interview-insight-ai\backend; .\venv_new\Scripts\Activate.ps1; uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 🛑 Stopping the Server

To stop the server, press `Ctrl+C` in the terminal.

## ⚠️ Expected Warnings (Normal)

You may see these warnings - they are normal and don't affect basic functionality:

```
WARNING - MediaPipe not available: No module named 'mediapipe'
ERROR - Failed to load Whisper model: No module named 'whisper'
```

These are optional AI features that can be installed later if needed.

## 🔧 Troubleshooting

### Issue: "No module named 'app'"

**Solution:** Make sure you're running the command from the `backend` directory:

```powershell
cd D:\Adharsh\Projects\interview-insight-ai\backend
```

### Issue: "Access denied" when installing packages

**Solution:** Make sure your virtual environment is activated:

```powershell
.\venv_new\Scripts\Activate.ps1
```

### Issue: "ModuleNotFoundError" for any dependency

**Solution:** Reinstall the missing package:

```powershell
pip install [package-name]
```

## 📁 Project Structure

```
backend/
├── app/
│   ├── main.py          # FastAPI application entry point
│   ├── config.py        # Application configuration
│   ├── database.py      # Database setup
│   ├── models.py        # Database models
│   ├── schemas.py       # Pydantic schemas
│   ├── routes/          # API route handlers
│   └── services/        # Business logic services
├── venv_new/            # Virtual environment (created by you)
├── requirements.txt     # Python dependencies
└── test_server.py       # Simple test server
```

## 🎯 Next Steps

1. **Test the API**: Visit http://localhost:8000/api/docs to explore the API endpoints
2. **Frontend Setup**: Set up the React frontend to connect to this backend
3. **Database**: The SQLite database is created automatically
4. **Development**: Start building your interview simulation features!

## 💡 Tips for Beginners

- Always activate the virtual environment before running commands
- Keep the terminal open while developing to see logs
- Use `--reload` flag during development for automatic server restarts
- Check the API documentation at `/api/docs` to understand available endpoints

---

**Happy Coding! 🎉**

If you encounter any issues not covered here, check the terminal output for specific error messages and solutions.