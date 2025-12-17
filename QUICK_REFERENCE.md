# Interview Insight AI - Quick Reference Guide

## 🎯 Start Here

1. **First Time?** → Read `README.md` (5 min)
2. **Setup Quick?** → Run `./setup.sh` or `docker-compose up -d` (2 min)
3. **Want Details?** → Read `GETTING_STARTED.md` (10 min)
4. **Deploy to Production?** → Read `DEPLOYMENT.md` (20 min)

---

## 📍 File Navigation Guide

### Essential Files (Start with these)

| File | Purpose | Read Time |
|------|---------|-----------|
| `README.md` | Main documentation & quick start | 5 min |
| `GETTING_STARTED.md` | Comprehensive getting started guide | 10 min |
| `setup.sh` | One-command setup script | 1 min |
| `.env.example` (both) | Environment configuration | 2 min |

### Backend Files

```
backend/
├── app/
│   ├── main.py                   ← FastAPI app entry point
│   ├── config.py                 ← Configuration from .env
│   ├── database.py               ← Database connection
│   ├── models.py                 ← Database schema
│   ├── schemas.py                ← API input/output validation
│   ├── auth.py                   ← JWT authentication logic
│   ├── routes/
│   │   ├── auth.py              ← /api/auth endpoints
│   │   ├── questions.py          ← /api/questions endpoints
│   │   ├── interviews.py         ← /api/interviews endpoints
│   │   ├── responses.py          ← /api/responses endpoints
│   │   └── feedback.py           ← /api/feedback endpoints
│   └── services/
│       └── ai_service.py         ← AI/ML logic
├── requirements.txt              ← Python dependencies
├── Dockerfile                    ← Docker image
└── .env.example                  ← Environment template
```

**Total Backend Code:** ~2,000 lines of Python

### Frontend Files

```
frontend/
├── src/
│   ├── App.jsx                   ← Main app with routing
│   ├── index.js                  ← React entry point
│   ├── pages/
│   │   ├── Login.jsx             ← Login page
│   │   ├── Signup.jsx            ← Registration page
│   │   ├── Dashboard.jsx         ← Interview list
│   │   ├── Interview.jsx         ← Main interview
│   │   └── Report.jsx            ← Performance report
│   ├── components/
│   │   ├── Webcam.jsx            ← Video capture
│   │   ├── Microphone.jsx        ← Audio recording
│   │   ├── Timer.jsx             ← Question timer
│   │   └── LoadingSpinner.jsx    ← Loading indicator
│   ├── hooks/
│   │   ├── useAuth.js            ← Auth context
│   │   ├── useWebcam.js          ← Webcam control
│   │   └── useMicrophone.js      ← Audio control
│   ├── services/
│   │   ├── api.js                ← Axios client
│   │   ├── auth.js               ← Auth operations
│   │   └── interview.js          ← Interview API
│   ├── context/
│   │   └── AuthContext.jsx       ← Auth state
│   └── styles/
│       └── index.css             ← Global CSS
├── public/
│   └── index.html                ← HTML template
├── package.json                  ← Node dependencies
├── tailwind.config.js            ← Tailwind config
├── Dockerfile                    ← Docker image
└── .env.example                  ← Environment template
```

**Total Frontend Code:** ~3,500 lines of React/JS

### Configuration Files

```
interview-insight-ai/
├── docker-compose.yml            ← Multi-container setup
├── setup.sh                       ← Automated setup
├── config/
│   └── questions.json            ← Interview templates
├── Documentation/
│   ├── README.md                 ← Main docs
│   ├── GETTING_STARTED.md        ← Getting started
│   ├── DEPLOYMENT.md             ← Production guide
│   ├── PROJECT_STRUCTURE.md      ← Architecture
│   └── INDEX.md                  ← This file
```

---

## 🔄 Request Flow

### User Authentication Flow
```
Frontend (Login.jsx)
  → POST /api/auth/login (auth.js)
    → Backend (routes/auth.py)
      → Verify credentials (auth.py)
      → Generate JWT tokens
    ← Return tokens
  → Store tokens (localStorage)
  → Redirect to Dashboard
```

### Interview Flow
```
Frontend (Dashboard.jsx)
  → GET /api/questions/templates (interview.js)
    → Backend fetches from DB
  ← Display templates
  → User clicks "Start Interview"
  → POST /api/interviews/start
    ← Get interview session
  → Navigate to Interview.jsx
    → GET /api/interviews/{id}/questions
    ← Load questions
  → POST /api/responses/{id}/{q_id}
    → Backend (ai_service.py)
      → Whisper: transcribe audio
      → LLM: analyze response
      → MediaPipe: detect expression
      ← Return scores & feedback
  → Get next question or show report
```

---

## 📊 Database Schema

```
Users
  ├── id (UUID)
  ├── email (String, unique)
  ├── password_hash
  ├── full_name
  └── created_at

InterviewTemplates
  ├── id (Integer)
  ├── name (String) - "HR", "Technical", "Managerial"
  └── questions (Relationship)

Questions
  ├── id (Integer)
  ├── template_id (FK)
  ├── question_text
  ├── category
  ├── difficulty
  └── time_limit

Interviews
  ├── id (UUID)
  ├── user_id (FK)
  ├── template_name
  ├── status
  ├── start_time
  ├── end_time
  ├── total_score
  └── responses (Relationship)

Responses
  ├── id (UUID)
  ├── interview_id (FK)
  ├── question_id (FK)
  ├── response_text
  ├── confidence_score
  ├── fluency_score
  ├── relevance_score
  └── expression_metrics (JSON)

UserAnalytics
  ├── user_id (FK)
  ├── total_interviews
  ├── average_confidence
  ├── average_fluency
  └── improvement_trend
```

---

## 🔧 Common Modifications

### Add New Interview Question

1. **Edit** `config/questions.json` - Add question
2. **Or** Use API `POST /api/questions`
3. **Reload** - Template auto-loads in dashboard

### Change AI Model

1. **Edit** `backend/.env`:
   ```bash
   LLM_MODEL_NAME=flan-t5-base    # Different model
   USE_OPENAI_API=True             # Or use OpenAI
   OPENAI_API_KEY=sk-...
   ```
2. **Restart** Backend: `docker-compose restart backend`
3. **Done** - Model loads automatically

### Customize Scoring

1. **Edit** `backend/app/services/ai_service.py`
   - Modify `analyze_response()` method
   - Adjust scoring logic
2. **Edit** `frontend/src/pages/Report.jsx`
   - Update display logic
3. **Test** - Restart containers

### Add New API Endpoint

1. **Create** new file in `backend/app/routes/` or edit existing
2. **Add** function with decorator `@router.get()`, `@router.post()`, etc.
3. **Import** in `backend/app/main.py`
4. **Add** to router: `app.include_router()`
5. **Test** - Restart backend

---

## 🚀 Deployment Checklist

### Before Production
- [ ] Read `DEPLOYMENT.md`
- [ ] Change `SECRET_KEY` in `backend/.env`
- [ ] Set `DEBUG=False`
- [ ] Configure database (PostgreSQL recommended)
- [ ] Enable HTTPS/SSL
- [ ] Set up monitoring (Sentry/Datadog)
- [ ] Configure backups
- [ ] Run security audit
- [ ] Load test with `wrk` or `ab`
- [ ] Set up CI/CD pipeline

### Deployment
- [ ] Build Docker images: `docker-compose build`
- [ ] Push to registry: `docker push ...`
- [ ] Deploy to cloud/server
- [ ] Configure load balancer
- [ ] Enable auto-scaling
- [ ] Set up monitoring alerts

---

## 📈 Performance Tips

### Backend
```python
# Use pagination
@router.get("/api/interviews")
async def get_interviews(limit: int = 20, offset: int = 0):
    return db.query(Interview).limit(limit).offset(offset).all()

# Add database indexes
# Already done in models.py

# Use caching
from functools import lru_cache
@lru_cache(maxsize=128)
def get_questions():
    return db.query(Question).all()
```

### Frontend
```jsx
// Lazy load components
const Report = lazy(() => import('./pages/Report'));

// Memoize expensive components
const Dashboard = memo(() => { ... });

// Use useCallback to prevent re-renders
const handleSubmit = useCallback(() => { ... }, []);

// Code split routes
const routes = [
  { path: 'dashboard', component: lazy(() => import('./Dashboard')) }
];
```

---

## 🐛 Debugging Tips

### Backend Debug
```bash
# View logs
docker-compose logs -f backend

# Access shell
docker-compose exec backend bash

# Check API
curl http://localhost:8000/api/config
curl http://localhost:8000/health

# Test database
docker-compose exec backend python -c "from app.database import SessionLocal; print(SessionLocal().query(...).all())"
```

### Frontend Debug
```bash
# View logs
docker-compose logs -f frontend

# Browser console
F12 → Console tab

# React DevTools
Install React DevTools Chrome extension

# Network tab
F12 → Network → See all API calls
```

### Common Issues
```
❌ Webcam not working
✅ Check browser permissions
✅ Try different browser
✅ Check camera not in use

❌ Microphone errors
✅ Check system audio settings
✅ Check browser permissions
✅ Verify input device selected

❌ Database connection failed
✅ Check DATABASE_URL in .env
✅ Verify PostgreSQL running
✅ Check network connectivity

❌ Models not loading
✅ Check disk space (2-5GB needed)
✅ Check internet connection
✅ Try smaller model
```

---

## 📞 API Quick Reference

### Authentication
```
POST /api/auth/signup          Create account
POST /api/auth/login           Login
GET  /api/auth/me              Get current user
POST /api/auth/logout          Logout
```

### Interviews
```
POST /api/interviews/start     Start interview
GET  /api/interviews           List user's interviews
GET  /api/interviews/{id}      Get interview details
POST /api/interviews/{id}/complete  Complete interview
```

### Questions
```
GET  /api/questions            Get all questions
GET  /api/questions/{id}       Get question details
GET  /api/questions/templates  Get interview templates
```

### Responses
```
POST /api/responses/{i}/{q}    Submit response
GET  /api/responses/{id}       Get interview responses
```

### Feedback
```
GET  /api/feedback/interview/{id}/report      Get report
POST /api/feedback/interview/{id}/export-pdf  Export PDF
GET  /api/feedback/user/analytics             Get analytics
```

---

## 🎓 Learning Path

### Week 1: Understand the Project
- [ ] Read README.md
- [ ] Read PROJECT_STRUCTURE.md
- [ ] Explore code structure
- [ ] Run setup.sh and test app
- [ ] Read GETTING_STARTED.md

### Week 2: Customize for Your Needs
- [ ] Modify config/questions.json
- [ ] Change AI models in .env
- [ ] Add custom CSS to frontend
- [ ] Test all features
- [ ] Run load tests

### Week 3: Deploy
- [ ] Read DEPLOYMENT.md
- [ ] Choose cloud provider
- [ ] Configure environment
- [ ] Deploy application
- [ ] Set up monitoring

### Week 4: Extend
- [ ] Add new features
- [ ] Create custom hooks
- [ ] Add new API endpoints
- [ ] Optimize performance
- [ ] Write tests

---

## 💾 File Sizes & Statistics

```
Backend:
  Total: ~2,000 lines
  Largest file: schemas.py (350 lines)
  
Frontend:
  Total: ~3,500 lines
  Largest file: Interview.jsx (400 lines)
  
Documentation:
  Total: ~1,200 lines
  
Database:
  Tables: 7
  Indexes: 4
  
API Endpoints: 20+
```

---

## ✅ Pre-Flight Checklist

Before launching:
- [ ] All services running (`docker-compose ps`)
- [ ] Frontend accessible (http://localhost:3000)
- [ ] Backend responding (http://localhost:8000/health)
- [ ] Can create account
- [ ] Can login
- [ ] Can start interview
- [ ] Can submit response
- [ ] Can view report
- [ ] PDF export works
- [ ] No errors in logs

---

## 🎉 You're Ready!

Everything is set up and ready to go. 

**To get started:**
```bash
./setup.sh
```

**Then access:**
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/api/docs

**Questions?** Check the relevant documentation file from this guide.

---

**Made with ❤️ - Interview Insight AI Team**
