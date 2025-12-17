# Interview Insight AI - Project Architecture

## 📁 Folder Structure

```
interview-insight-ai/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI app initialization
│   │   ├── config.py               # Configuration & environment
│   │   ├── models.py               # SQLAlchemy models
│   │   ├── schemas.py              # Pydantic schemas
│   │   ├── database.py             # DB connection
│   │   ├── auth.py                 # JWT authentication
│   │   ├── middleware.py           # CORS & auth middleware
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py             # Auth endpoints
│   │   │   ├── questions.py        # Question management
│   │   │   ├── interviews.py       # Interview lifecycle
│   │   │   ├── responses.py        # Response capture & analysis
│   │   │   └── feedback.py         # Analytics & feedback
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── ai_service.py       # LLM inference
│   │   │   ├── speech_service.py   # Speech-to-text
│   │   │   ├── expression_service.py # Emotion/expression analysis
│   │   │   └── report_service.py   # Report generation
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── jwt_handler.py      # JWT utilities
│   │       └── validators.py       # Validation helpers
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_auth.py
│   │   └── test_interviews.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .env.example
│   └── run.sh
│
├── frontend/
│   ├── public/
│   │   ├── index.html
│   │   └── favicon.ico
│   ├── src/
│   │   ├── index.js
│   │   ├── App.jsx
│   │   ├── pages/
│   │   │   ├── Login.jsx           # Authentication
│   │   │   ├── Signup.jsx          # User registration
│   │   │   ├── Dashboard.jsx       # Interview list & templates
│   │   │   ├── Interview.jsx       # Main interview page
│   │   │   ├── Report.jsx          # Analytics & feedback
│   │   │   └── NotFound.jsx        # 404 page
│   │   ├── components/
│   │   │   ├── Webcam.jsx          # Webcam feed + expression tracking
│   │   │   ├── Microphone.jsx      # Audio capture & transcription
│   │   │   ├── QuestionDisplay.jsx # Question UI
│   │   │   ├── Timer.jsx           # Question timer
│   │   │   ├── AnalyticsPanel.jsx  # Live metrics
│   │   │   ├── ExpressionMetrics.jsx # Face metrics display
│   │   │   └── LoadingSpinner.jsx  # Loading states
│   │   ├── hooks/
│   │   │   ├── useAuth.js          # Auth context hook
│   │   │   ├── useWebcam.js        # Webcam hook
│   │   │   ├── useMicrophone.js    # Microphone hook
│   │   │   └── useExpressionTracking.js
│   │   ├── services/
│   │   │   ├── api.js              # API client
│   │   │   ├── auth.js             # Auth service
│   │   │   └── interview.js        # Interview service
│   │   ├── styles/
│   │   │   ├── index.css           # Global styles
│   │   │   └── tailwind.css        # Tailwind config
│   │   ├── utils/
│   │   │   ├── constants.js
│   │   │   ├── validators.js
│   │   │   └── storage.js          # LocalStorage helpers
│   │   └── context/
│   │       └── AuthContext.jsx     # Auth state management
│   ├── package.json
│   ├── Dockerfile
│   ├── .env.example
│   └── tailwind.config.js
│
├── docker-compose.yml              # Orchestration
├── .env.example                    # Environment template
├── README.md                       # Setup instructions
└── DEPLOYMENT.md                  # Deployment guide
```

## 🏗️ Architecture Overview

### Backend Architecture (FastAPI)

```
┌─────────────────────────────────────────┐
│         React Frontend (Port 3000)      │
└────────────────────┬────────────────────┘
                     │ (REST API + WebSocket)
┌────────────────────▼────────────────────┐
│     FastAPI Backend (Port 8000)         │
├─────────────────────────────────────────┤
│ Routes Layer                            │
│  ├─ Auth (JWT)                          │
│  ├─ Questions (CRUD)                    │
│  ├─ Interviews (Session management)     │
│  ├─ Responses (Capture & store)         │
│  └─ Feedback (Analytics)                │
├─────────────────────────────────────────┤
│ Services Layer                          │
│  ├─ AI Service (Whisper + LLaMA)        │
│  ├─ Speech Service (STT)                │
│  ├─ Expression Service (MediaPipe)      │
│  └─ Report Service (PDF generation)     │
├─────────────────────────────────────────┤
│ Data Layer                              │
│  └─ PostgreSQL / SQLite                 │
└─────────────────────────────────────────┘
```

### Frontend Architecture (React)

```
┌─────────────────────────────────────────┐
│      App.jsx (Main Router)              │
├─────────────────────────────────────────┤
│ Context: AuthContext                    │
│ State: User, Token, Interviews          │
├─────────────────────────────────────────┤
│ Pages Layer                             │
│  ├─ Login/Signup                        │
│  ├─ Dashboard                           │
│  ├─ Interview (Real-time)               │
│  └─ Report                              │
├─────────────────────────────────────────┤
│ Components Layer                        │
│  ├─ Webcam (TensorFlow.js + MediaPipe)  │
│  ├─ Microphone (Web Audio API)          │
│  └─ Analytics (Real-time metrics)       │
├─────────────────────────────────────────┤
│ Services & Hooks                        │
│  ├─ useAuth, useWebcam, useMicrophone   │
│  └─ API client (axios)                  │
└─────────────────────────────────────────┘
```

## 🔄 Data Flow

### Interview Session Flow

1. **User Login** → JWT token stored
2. **Select Template** → Load questions from DB/config
3. **Start Interview** → Create interview session
4. **Webcam + Microphone Active** → Real-time processing
5. **User Speaks** → Speech-to-text (Whisper)
6. **AI Analysis** → Expression tracking (MediaPipe), text processing
7. **Next Question** → AI generates follow-up or moves to next question
8. **Generate Report** → Compile feedback, scores, insights
9. **View Report** → Display PDF/HTML report

## 🛠️ Technology Stack Details

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Backend | FastAPI | REST API framework |
| Database | PostgreSQL/SQLite | User data & interview history |
| Auth | JWT + bcrypt | Secure authentication |
| AI/LLM | LLaMA 2 (HuggingFace) or OpenAI API | Interview logic |
| STT | Whisper (OpenAI local) | Speech-to-text |
| Expression | MediaPipe + TensorFlow.js | Facial expression tracking |
| Frontend | React 18 | UI framework |
| Styling | Tailwind CSS | Utility-first CSS |
| HTTP | Axios | API requests |
| Video/Audio | WebRTC + Web Audio API | Media capture |

## 📊 Database Schema

### Users Table
- `id` (UUID)
- `email` (String, unique)
- `password_hash` (String)
- `name` (String)
- `created_at` (DateTime)
- `updated_at` (DateTime)

### Interviews Table
- `id` (UUID)
- `user_id` (FK → Users)
- `template_name` (String)
- `start_time` (DateTime)
- `end_time` (DateTime)
- `status` (enum: pending, in_progress, completed)
- `score` (Float)

### Responses Table
- `id` (UUID)
- `interview_id` (FK → Interviews)
- `question_id` (Integer)
- `response_text` (Text)
- `confidence_score` (Float)
- `expression_metrics` (JSON)
- `ai_feedback` (Text)
- `timestamp` (DateTime)

### Questions Table
- `id` (Integer, auto)
- `category` (String)
- `question_text` (Text)
- `template` (String)
- `difficulty` (enum: easy, medium, hard)
- `order` (Integer)

## 🔐 Security Features

- JWT-based authentication with refresh tokens
- Password hashing with bcrypt
- CORS configuration
- Rate limiting on API endpoints
- Input validation with Pydantic
- SQL injection prevention via ORM
- Environment variable management

## 📈 Deployment

- **Backend**: Docker container + Kubernetes ready
- **Frontend**: Docker container + CDN ready
- **Database**: Docker PostgreSQL service
- **Orchestration**: docker-compose for local dev

