"""
Routes for interview session management.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.database import get_db
from app.models import User, Interview, Question, InterviewTemplate, InterviewStatus
from app.schemas import (
    InterviewCreate,
    InterviewResponse,
    InterviewSummary,
    ResponseDetail
)
from app.auth import get_current_user
from app.services.ai_service import llm_service
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/start", response_model=InterviewResponse, status_code=status.HTTP_201_CREATED)
async def start_interview(
    interview_data: InterviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Start a new interview session with sequential validation.
    
    Args:
        interview_data: Interview configuration
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Interview session details
    """
    
    # Verify template exists
    template = db.query(InterviewTemplate).filter(
        InterviewTemplate.name == interview_data.template_name
    ).first()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview template not found"
        )
    
    # Sequential validation: Check if prerequisites are met
    template_sequence = ["HR", "Technical", "Managerial"]
    template_name = interview_data.template_name
    
    if template_name in template_sequence:
        current_index = template_sequence.index(template_name)
        
        # Check if previous interviews are completed
        for i in range(current_index):
            prereq_template = template_sequence[i]
            prereq_completed = db.query(Interview).filter(
                Interview.user_id == current_user.id,
                Interview.template_name == prereq_template,
                Interview.status == InterviewStatus.COMPLETED
            ).first()
            
            if not prereq_completed:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"You must complete the {prereq_template} interview before starting {template_name}"
                )
    
    # Create interview session
    new_interview = Interview(
        user_id=current_user.id,
        template_name=interview_data.template_name,
        status=InterviewStatus.PENDING
    )
    
    db.add(new_interview)
    db.commit()
    db.refresh(new_interview)
    
    logger.info(f"✓ Interview started: {new_interview.id} for user {current_user.email}")
    
    return InterviewResponse.from_orm(new_interview)


@router.get("", response_model=List[InterviewSummary])
async def get_user_interviews(
    status: str = None,
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's interview history.
    
    Args:
        status: Filter by status (pending, in_progress, completed)
        limit: Number of results
        offset: Pagination offset
        current_user: Current user
        db: Database session
        
    Returns:
        List of interviews
    """
    
    query = db.query(Interview).filter(Interview.user_id == current_user.id)
    
    if status:
        query = query.filter(Interview.status == status)
    
    interviews = query.order_by(
        Interview.created_at.desc()
    ).offset(offset).limit(limit).all()
    
    return [InterviewSummary.from_orm(i) for i in interviews]


@router.get("/{interview_id}", response_model=InterviewResponse)
async def get_interview(
    interview_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get interview details.
    
    Args:
        interview_id: Interview ID
        current_user: Current user
        db: Database session
        
    Returns:
        Interview details with responses
    """
    
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    return InterviewResponse.from_orm(interview)


@router.post("/{interview_id}/start")
async def mark_interview_started(
    interview_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Mark interview as started and set start time.
    
    Args:
        interview_id: Interview ID
        current_user: Current user
        db: Database session
        
    Returns:
        Updated interview
    """
    
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    if interview.status != InterviewStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Interview already started"
        )
    
    interview.status = InterviewStatus.IN_PROGRESS
    interview.start_time = datetime.utcnow()
    
    db.commit()
    db.refresh(interview)
    
    logger.info(f"✓ Interview started: {interview_id}")
    
    return InterviewResponse.from_orm(interview)


@router.post("/{interview_id}/complete")
async def complete_interview(
    interview_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Complete interview and generate final scores.
    
    Args:
        interview_id: Interview ID
        current_user: Current user
        db: Database session
        
    Returns:
        Completed interview with scores and feedback
    """
    
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    if interview.status == InterviewStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Interview already completed"
        )
    
    interview.end_time = datetime.utcnow()
    interview.status = InterviewStatus.COMPLETED
    
    # Calculate scores from responses
    responses = interview.responses
    if responses:
        avg_confidence = sum(r.confidence_score or 0 for r in responses) / len(responses)
        avg_fluency = sum(r.fluency_score or 0 for r in responses) / len(responses)
        avg_relevance = sum(r.relevance_score or 0 for r in responses) / len(responses)
        avg_expression = 75.0  # Default expression score
        
        interview.confidence_score = avg_confidence
        interview.fluency_score = avg_fluency
        interview.relevance_score = avg_relevance
        interview.expression_score = avg_expression
        interview.total_score = (avg_confidence + avg_fluency + avg_relevance + avg_expression) / 4
        
        # Generate AI feedback
        interview.ai_feedback = llm_service.generate_interview_feedback(
            responses=[r.response_text for r in responses],
            metrics={
                "confidence": avg_confidence,
                "fluency": avg_fluency,
                "relevance": avg_relevance,
                "expression": avg_expression
            }
        )
    
    db.commit()
    db.refresh(interview)
    
    logger.info(f"✓ Interview completed: {interview_id} with score {interview.total_score}")
    
    return InterviewResponse.from_orm(interview)


@router.post("/{interview_id}/abandon")
async def abandon_interview(
    interview_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Abandon interview session.
    
    Args:
        interview_id: Interview ID
        current_user: Current user
        db: Database session
        
    Returns:
        Updated interview
    """
    
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    if interview.status == InterviewStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot abandon completed interview"
        )
    
    interview.status = InterviewStatus.ABANDONED
    interview.end_time = datetime.utcnow()
    
    db.commit()
    db.refresh(interview)
    
    logger.info(f"✓ Interview abandoned: {interview_id}")
    
    return {"message": "Interview abandoned successfully"}


@router.get("/{interview_id}/questions")
async def get_interview_questions(
    interview_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get questions for an interview.
    
    Args:
        interview_id: Interview ID
        current_user: Current user
        db: Database session
        
    Returns:
        List of questions for the interview
    """
    
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    template = db.query(InterviewTemplate).filter(
        InterviewTemplate.name == interview.template_name
    ).first()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    questions = db.query(Question).filter(
        Question.template_id == template.id,
        Question.is_active == True
    ).order_by(Question.order).all()
    
    return {
        "interview_id": interview_id,
        "template_name": interview.template_name,
        "total_questions": len(questions),
        "questions": questions
    }


@router.post("/{interview_id}/next-question")
async def get_next_question(
    interview_id: str,
    last_response: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get next question or generate follow-up based on response.
    
    Args:
        interview_id: Interview ID
        last_response: User's response to previous question
        current_user: Current user
        db: Database session
        
    Returns:
        Next question
    """
    
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    # Get current question number
    response_count = len(interview.responses)
    
    template = db.query(InterviewTemplate).filter(
        InterviewTemplate.name == interview.template_name
    ).first()
    
    questions = db.query(Question).filter(
        Question.template_id == template.id,
        Question.is_active == True
    ).order_by(Question.order).all()
    
    if response_count >= len(questions):
        return {"message": "All questions completed", "is_complete": True}
    
    next_question = questions[response_count]
    
    # If follow-up is enabled and there's a response, generate follow-up
    if last_response and next_question.follow_up_enabled and response_count > 0:
        follow_up = llm_service.generate_next_question(
            previous_response=last_response,
            current_question=next_question.question_text,
            category=next_question.category
        )
        return {
            "question_id": next_question.id,
            "is_follow_up": True,
            "question_text": follow_up,
            "time_limit": next_question.time_limit
        }
    
    return {
        "question_id": next_question.id,
        "is_follow_up": False,
        "question_text": next_question.question_text,
        "category": next_question.category,
        "time_limit": next_question.time_limit,
        "question_number": response_count + 1,
        "total_questions": len(questions)
    }
