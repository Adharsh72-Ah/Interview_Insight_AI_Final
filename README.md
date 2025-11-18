# Interview Insight AI 🎯

An AI-powered interview simulation platform that provides real-time feedback using local AI models, webcam expression tracking, and microphone input analysis.

## 🌟 Features

✅ **User Authentication** - Secure JWT-based login/signup system  
✅ **Interview Templates** - Pre-configured HR, Technical, and Managerial interview templates  
✅ **Real-time Feedback** - AI analyzes responses for confidence, fluency, and relevance  
✅ **Webcam Expression Tracking** - Detects facial expressions and body language  
✅ **Speech-to-Text** - Converts audio responses to text using Whisper  
✅ **Comprehensive Analytics** - Performance metrics, progress tracking, and detailed reports  
✅ **PDF Export** - Download interview reports as PDF  
✅ **Responsive Design** - Mobile-friendly interface with Tailwind CSS  

## 🏗️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | FastAPI, Python, SQLAlchemy, PostgreSQL/SQLite |
| **Frontend** | React 18, Tailwind CSS, Axios |
| **AI/ML** | OpenAI Whisper (STT), HuggingFace Models (LLM), MediaPipe (Expression) |
| **DevOps** | Docker, Docker Compose |

## 📋 Prerequisites

- Docker & Docker Compose (recommended) or
- Python 3.11+
- Node.js 18+
- npm or yarn

## 🚀 Quick Start (with Docker)

### 1. Clone Repository
```bash
cd interview-insight-ai
```

### 2. Set Up Environment Variables

**Backend (.env file in backend/ directory):**
```bash
cp backend/.env.example backend/.env
# Edit backend/.env and change SECRET_KEY and other settings
```

**Frontend (.env file in frontend/ directory):**
```bash
cp frontend/.env.example frontend/.env
```

### 3. Run with Docker Compose
```bash
# Build and start all services
docker-compose up --build

# Run in background
docker-compose up -d
```

### 4. Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/docs

## 🖥️ Manual Setup (Local Development)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.example .env

# Start development server
npm start
```

The application will open at http://localhost:3000

## 📂 Project Structure

```
interview-insight-ai/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app
│   │   ├── models.py               # Database models
│   │   ├── schemas.py              # Pydantic schemas
│   │   ├── auth.py                 # JWT authentication
│   │   ├── routes/                 # API endpoints
│   │   ├── services/               # Business logic
│   │   └── config.py               # Configuration
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── pages/                  # React pages
│   │   ├── components/             # React components
│   │   ├── hooks/                  # Custom hooks
│   │   ├── services/               # API client
│   │   ├── context/                # Context providers
│   │   └── App.jsx                 # Main app component
│   ├── public/
│   ├── package.json
│   ├── Dockerfile
│   ├── tailwind.config.js
│   └── .env.example
│
└── docker-compose.yml
```

## 🔧 Configuration

### Changing AI Models

**Local LLM Models:**
In `backend/.env`:
```bash
LLM_MODEL_NAME=gpt2          # Options: gpt2, distilbert-base
USE_OPENAI_API=False
```

**Using OpenAI API:**
```bash
USE_OPENAI_API=True
OPENAI_API_KEY=your-api-key-here
```

**Speech-to-Text Models:**
```bash
STT_MODEL_NAME=base          # Options: tiny, base, small, medium, large
```

### Database Configuration

**SQLite (Development):**
```bash
DATABASE_URL=sqlite:///./interview_insight.db
```

**PostgreSQL (Production):**
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/interview_insight_db
```

## 📖 API Endpoints

### Authentication
- `POST /api/auth/signup` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh access token
- `GET /api/auth/me` - Get current user

### Interviews
- `POST /api/interviews/start` - Start new interview
- `GET /api/interviews` - Get user's interview history
- `GET /api/interviews/{id}` - Get interview details
- `POST /api/interviews/{id}/complete` - Complete interview

### Responses
- `POST /api/responses/{interview_id}/{question_id}` - Submit response
- `GET /api/responses/{interview_id}` - Get interview responses

### Feedback & Analytics
- `GET /api/feedback/interview/{id}/report` - Get interview report
- `GET /api/feedback/user/analytics` - Get user analytics
- `POST /api/feedback/interview/{id}/export-pdf` - Export report as PDF

### Questions
- `GET /api/questions` - Get all questions
- `GET /api/questions/templates` - Get interview templates

## 🎯 Usage Guide

### 1. Sign Up
Create an account with your email and password.

### 2. Select Interview Template
Choose from available templates:
- **HR Interview** - Behavioral questions
- **Technical Interview** - Technical skills assessment
- **Managerial Interview** - Leadership and strategy

### 3. Start Interview
- Enable webcam and microphone permissions
- Read the question carefully
- Click "Start Recording" when ready

### 4. Record Response
- Speak clearly and confidently
- Maintain eye contact with camera
- System captures expression metrics
- Audio is transcribed in real-time

### 5. Review Report
After completing all questions:
- View performance metrics
- Read AI-generated feedback
- Download report as PDF
- Compare with previous interviews

## 🔐 Security

- ✅ JWT authentication with refresh tokens
- ✅ Password hashing with bcrypt
- ✅ SQL injection prevention via ORM
- ✅ CORS configuration
- ✅ Environment variable management
- ✅ API rate limiting (configurable)

## 🚀 Deployment

### Docker Deployment
```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Kubernetes Deployment
```bash
# Create ConfigMaps
kubectl create configmap backend-config --from-env-file=backend/.env
kubectl create configmap frontend-config --from-env-file=frontend/.env

# Apply manifests
kubectl apply -f k8s/
```

### Cloud Deployment (AWS, GCP, Azure)
See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed cloud deployment instructions.

## 📊 Database Migration

If updating models:
```bash
# Backend directory
cd backend

# Generate migration (if using Alembic)
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

## 🐛 Troubleshooting

### Webcam not working
- Check browser camera permissions
- Try a different browser
- Ensure camera is not in use by another app

### Microphone issues
- Check browser microphone permissions
- Check system audio settings
- Try `REACT_APP_ENABLE_EXPRESSION_TRACKING=false`

### Database connection errors
- Verify PostgreSQL is running
- Check `DATABASE_URL` configuration
- Ensure database user has correct permissions

### LLM model not loading
- Check available disk space (models require 2-5GB)
- Try downloading models manually: `python -m spacy download en_core_web_sm`
- Fall back to OpenAI API if local models fail

## 📈 Performance Optimization

- Use `compression` middleware
- Enable browser caching for static assets
- Optimize image sizes
- Use lazy loading for components
- Enable production mode in React build

## 🤝 Contributing

1. Fork repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📝 License

This project is licensed under the MIT License - see LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI Whisper for speech-to-text
- HuggingFace for language models
- MediaPipe for expression detection
- FastAPI and React communities

## 📞 Support

For issues and questions:
- GitHub Issues: [Create an issue](https://github.com/yourname/interview-insight-ai/issues)
- Email: support@interviewinsight.ai
- Documentation: [Full Docs](./docs)

---

**Made with ❤️ by the Interview Insight AI Team**
