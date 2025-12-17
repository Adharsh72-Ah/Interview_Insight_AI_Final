# How to Start an Interview

This guide explains how to use the Interview Insight AI system.

## 📋 Prerequisites

1. **Backend running**: Make sure the backend server is running on `http://localhost:8000`
2. **Frontend running**: Make sure the frontend is running on `http://localhost:3000`
3. **User account**: You need to be logged in (signup/login completed)
4. **Questions populated**: Database should have questions (already done via `populate_questions.py`)

## 🚀 Interview Flow

### Step 1: Choose Interview Type

The system has 3 interview templates:

1. **HR Interview** - 5 questions, 10 minutes total
   - Behavioral and soft skills questions
   - Culture fit assessment
   
2. **Technical Interview** - 5 questions, 15 minutes total
   - Programming and system design questions
   - Technical problem-solving
   
3. **Managerial Interview** - 5 questions, 10 minutes total
   - Leadership and team management
   - Decision-making scenarios

### Step 2: Start Interview (API Workflow)

#### 1. **Create Interview Session**
```
POST /api/interviews/start
Headers: Authorization: Bearer <your_token>
Body: {
  "template_name": "HR"  // or "Technical" or "Managerial"
}
```

Response:
```json
{
  "id": "interview_uuid",
  "template_name": "HR",
  "status": "pending",
  "user_id": "user_uuid",
  "created_at": "2025-11-13T..."
}
```

#### 2. **Mark Interview as Started**
```
POST /api/interviews/{interview_id}/start
Headers: Authorization: Bearer <your_token>
```

This sets the interview status to "in_progress" and records the start time.

#### 3. **Get First Question**
```
GET /api/interviews/{interview_id}/questions
Headers: Authorization: Bearer <your_token>
```

Response:
```json
{
  "interview_id": "...",
  "template_name": "HR",
  "total_questions": 5,
  "questions": [
    {
      "id": 1,
      "question_text": "Tell me about yourself...",
      "category": "HR",
      "difficulty": "easy",
      "time_limit": 120,
      "order": 1
    },
    ...
  ]
}
```

#### 4. **Submit Response to Question**
```
POST /api/responses
Headers: Authorization: Bearer <your_token>
Body: {
  "interview_id": "interview_uuid",
  "question_id": 1,
  "response_text": "User's answer here...",
  "duration_seconds": 85.5
}
```

#### 5. **Get Next Question**
```
POST /api/interviews/{interview_id}/next-question
Headers: Authorization: Bearer <your_token>
Body: {
  "last_response": "User's previous answer..."
}
```

This will return the next question or a follow-up question based on the response.

#### 6. **Complete Interview**
```
POST /api/interviews/{interview_id}/complete
Headers: Authorization: Bearer <your_token>
```

This calculates final scores and generates AI feedback.

### Step 3: View Results

#### Get Interview Report
```
GET /api/interviews/{interview_id}
Headers: Authorization: Bearer <your_token>
```

Response includes:
- Overall scores (confidence, fluency, relevance, expression)
- Individual question responses
- AI-generated feedback
- Time taken

#### Get User's Interview History
```
GET /api/interviews?limit=10
Headers: Authorization: Bearer <your_token>
```

## 🎯 Frontend Usage

### Dashboard Page (`/dashboard`)
- View interview history
- Start new interview
- See performance metrics

### Interview Page (`/interview/:id`)
1. **Setup Phase**
   - Enable webcam and microphone
   - Test audio/video
   - Review instructions

2. **Interview Phase**
   - Question displayed
   - Timer counts down
   - Record response (audio/video)
   - Expression tracking (if enabled)
   - Submit answer

3. **Between Questions**
   - Short break
   - "Next Question" button
   - Progress indicator

4. **Completion**
   - Automatic redirect to report
   - Or manual "Finish Interview" button

### Report Page (`/report/:id`)
- Overall score breakdown
- Individual question scores
- AI feedback and suggestions
- Improvement recommendations

## 📊 Scoring System

Each response is scored on:
- **Confidence (0-100)**: Speaking pace, hesitations, filler words
- **Fluency (0-100)**: Clarity, grammar, coherence
- **Relevance (0-100)**: On-topic, completeness, examples
- **Expression (0-100)**: Eye contact, posture, facial expressions

**Total Score** = Average of all 4 metrics

## 🛠️ API Endpoints Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/auth/signup` | POST | Create account |
| `/api/auth/login` | POST | Login |
| `/api/questions/templates` | GET | List interview types |
| `/api/interviews/start` | POST | Create interview session |
| `/api/interviews/:id/start` | POST | Begin interview |
| `/api/interviews/:id/questions` | GET | Get all questions |
| `/api/interviews/:id/next-question` | POST | Get next question |
| `/api/responses` | POST | Submit answer |
| `/api/interviews/:id/complete` | POST | Finish interview |
| `/api/interviews/:id` | GET | Get interview report |
| `/api/interviews` | GET | List user's interviews |

## 💡 Tips for Users

1. **Preparation**
   - Quiet environment
   - Good lighting for webcam
   - Test microphone before starting

2. **During Interview**
   - Look at the camera (simulates eye contact)
   - Speak clearly and at moderate pace
   - Take a moment to think before answering
   - Use specific examples in your answers

3. **After Interview**
   - Review feedback carefully
   - Note areas for improvement
   - Practice weak areas
   - Retake interviews to track progress

## 🔧 Troubleshooting

### Can't start interview?
- Check if backend is running (`http://localhost:8000/health`)
- Verify you're logged in (valid JWT token)
- Make sure questions are populated in database

### Webcam/Mic not working?
- Grant browser permissions
- Check device settings
- Try refreshing the page

### Scores showing as 0?
- AI services might not be fully configured
- Check backend logs for errors
- Basic scoring should still work

## 📝 Next Steps

1. **Test the flow**: Create a test interview and go through all steps
2. **Frontend integration**: Implement these API calls in your React frontend
3. **Add features**: 
   - Real-time speech-to-text
   - Expression analysis
   - AI-powered follow-ups
   - Performance analytics dashboard
