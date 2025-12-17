# 🎨 Frontend Setup Guide - Interview Insight AI

This guide provides step-by-step instructions to set up and run the React frontend application. All commands listed here are tested and working.

## 📋 Prerequisites

- **Node.js 16+** and **npm** installed on your system
- **Backend server** running (follow [BACKEND_SETUP_GUIDE.md](BACKEND_SETUP_GUIDE.md) first)
- **Git** (for cloning the repository)
- **Windows PowerShell** (for Windows users)

## 🛠️ Setup Instructions

### Step 1: Navigate to Frontend Directory

```powershell
cd D:\Adharsh\Projects\interview-insight-ai\frontend
```

### Step 2: Verify Node.js and npm Installation

Check if Node.js and npm are properly installed:

```powershell
node --version
npm --version
```

**Expected output:**
```
v18.x.x (or higher)
9.x.x (or higher)
```

### Step 3: Install Dependencies

Install all required React and JavaScript dependencies:

```powershell
npm install
```

**Note:** This will install all packages listed in `package.json` including React, TailwindCSS, Axios, and other dependencies.

### Step 4: Setup Environment Variables

Create environment configuration file:

```powershell
copy .env.example .env
```

The `.env` file will contain:
```
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_WS_URL=ws://localhost:8000/ws
REACT_APP_DEBUG=false
REACT_APP_ENABLE_EXPRESSION_TRACKING=true
REACT_APP_MAX_AUDIO_LENGTH=600
REACT_APP_CHUNK_SIZE=1024
```

### Step 5: Start the Development Server

Launch the React development server:

```powershell
npm start
```

## ✅ Verification

If setup is successful, you should see:

```
Compiled successfully!

You can now view interview-insight-ai in the browser.

  Local:            http://localhost:3000
  On Your Network:  http://192.168.x.x:3000

Note that the development build is not optimized.
To create a production build, use npm run build.

webpack compiled with 0 errors
```

## 🌐 Access Your Application

Once running, you can access:

- **Main Application**: http://localhost:3000
- **Development Mode**: Hot reload enabled (changes automatically refresh)

## 🔄 Available Scripts

### Development
```powershell
npm start          # Start development server
npm test           # Run tests
npm run lint       # Check code quality
npm run format     # Format code with Prettier
```

### Production
```powershell
npm run build      # Create production build
```

## 🔗 Backend Connection

Ensure your backend is running before starting the frontend:

1. **Start Backend First**: Follow [BACKEND_SETUP_GUIDE.md](BACKEND_SETUP_GUIDE.md)
2. **Verify Backend**: Check http://localhost:8000/api/docs
3. **Start Frontend**: Run `npm start`

## 🛑 Stopping the Server

To stop the development server, press `Ctrl+C` in the terminal.

## ⚠️ Expected Behavior

### First Launch
- Browser should automatically open to http://localhost:3000
- You should see the Interview Insight AI login/homepage
- Console may show some warnings (normal for development)

### Hot Reload
- Changes to code automatically refresh the browser
- Errors appear in both terminal and browser console
- Save files to trigger automatic compilation

## 🔧 Troubleshooting

### Issue: "npm: command not found"

**Solution:** Install Node.js from https://nodejs.org/

### Issue: "Module not found" errors

**Solution:** Reinstall dependencies:

```powershell
rm -rf node_modules
rm package-lock.json
npm install
```

### Issue: "Port 3000 already in use"

**Solution:** Use a different port:

```powershell
# Windows
set PORT=3001 && npm start

# Or kill the process using port 3000
netstat -ano | findstr :3000
taskkill /PID [PID_NUMBER] /F
```

### Issue: Backend connection errors

**Solution:** Verify backend is running and check environment variables:

1. Ensure backend is at http://localhost:8000
2. Check `.env` file for correct `REACT_APP_API_URL`
3. Restart frontend after changing environment variables

### Issue: "HTTPS certificate errors" in development

**Solution:** Add to `.env`:

```
HTTPS=false
```

## 📁 Project Structure

```
frontend/
├── public/
│   ├── index.html       # Main HTML template
│   └── favicon.ico      # App icon
├── src/
│   ├── components/      # Reusable UI components
│   │   ├── LoadingSpinner.jsx
│   │   ├── Microphone.jsx
│   │   ├── Timer.jsx
│   │   └── Webcam.jsx
│   ├── pages/          # Main application pages
│   │   ├── Dashboard.jsx
│   │   ├── Interview.jsx
│   │   ├── Login.jsx
│   │   ├── Report.jsx
│   │   └── Signup.jsx
│   ├── services/       # API and backend communication
│   │   ├── api.js
│   │   ├── auth.js
│   │   └── interview.js
│   ├── context/        # React Context for state management
│   │   └── AuthContext.jsx
│   ├── hooks/          # Custom React hooks
│   │   ├── useAuth.js
│   │   ├── useMicrophone.js
│   │   └── useWebcam.js
│   ├── styles/         # CSS and styling
│   │   └── index.css
│   ├── App.jsx         # Main App component
│   └── index.js        # React app entry point
├── .env                # Environment variables (created by you)
├── .env.example        # Environment template
├── package.json        # Dependencies and scripts
├── tailwind.config.js  # TailwindCSS configuration
└── node_modules/       # Installed packages (auto-generated)
```

## 🎯 Key Features

The frontend includes:

- **🔐 Authentication**: Login/Signup pages with JWT token management
- **📊 Dashboard**: User profile and interview history
- **🎤 Interview Simulation**: Real-time audio/video recording
- **📈 Report Generation**: Performance analysis and feedback
- **📱 Responsive Design**: Mobile and desktop compatibility
- **🎨 Modern UI**: TailwindCSS styling with clean design

## 💡 Development Tips

### For Beginners:
- **Hot Reload**: Save files to see changes instantly
- **Browser DevTools**: Use F12 to debug and inspect elements  
- **Console Errors**: Check browser console for JavaScript errors
- **Network Tab**: Monitor API calls to backend in DevTools

### Component Development:
- Components are in `/src/components/`
- Pages are in `/src/pages/`
- API calls are in `/src/services/`
- Use React DevTools browser extension for debugging

### Styling:
- Uses **TailwindCSS** for styling
- Add classes directly to JSX elements
- Custom styles in `/src/styles/index.css`

## 🔄 Full Development Workflow

1. **Start Backend**: 
   ```powershell
   cd D:\Adharsh\Projects\interview-insight-ai\backend
   .\venv_new\Scripts\Activate.ps1
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Start Frontend** (new terminal):
   ```powershell
   cd D:\Adharsh\Projects\interview-insight-ai\frontend
   npm start
   ```

3. **Access Application**: http://localhost:3000

## 🚀 Next Steps

1. **Test the Application**: Create an account and explore features
2. **API Integration**: Verify frontend-backend communication
3. **Customize**: Modify components and styling as needed
4. **Deploy**: Use `npm run build` for production deployment

---

**Happy Coding! 🎉**

If you encounter any issues not covered here, check the browser console and terminal output for specific error messages.