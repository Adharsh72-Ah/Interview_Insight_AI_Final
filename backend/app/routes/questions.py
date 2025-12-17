"""
Routes for managing interview questions and templates.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, Question, InterviewTemplate
from app.schemas import (
    QuestionResponse,
    InterviewTemplateResponse,
    QuestionCreate,
    InterviewTemplateCreate
)
from app.auth import get_current_user
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


# ============= Template Routes (MUST come before /{question_id}) =============

@router.get("/templates", response_model=List[InterviewTemplateResponse])
async def get_templates(
    is_active: bool = True,
    db: Session = Depends(get_db)
):
    """
    Get all interview templates.
    
    Args:
        is_active: Filter by active status
        db: Database session
        
    Returns:
        List of templates
    """
    
    templates = db.query(InterviewTemplate).filter(
        InterviewTemplate.is_active == is_active
    ).all()
    
    return [InterviewTemplateResponse.from_orm(t) for t in templates]


@router.get("/templates/{template_id}", response_model=InterviewTemplateResponse)
async def get_template(template_id: int, db: Session = Depends(get_db)):
    """
    Get a specific template.
    
    Args:
        template_id: Template ID
        db: Database session
        
    Returns:
        Template details with questions
    """
    
    template = db.query(InterviewTemplate).filter(
        InterviewTemplate.id == template_id
    ).first()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    return InterviewTemplateResponse.from_orm(template)


@router.post("/templates", response_model=InterviewTemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_template(
    template_data: InterviewTemplateCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new interview template.
    
    Args:
        template_data: Template details
        current_user: Current user
        db: Database session
        
    Returns:
        Created template
    """
    
    # Check if template with same name exists
    existing = db.query(InterviewTemplate).filter(
        InterviewTemplate.name == template_data.name
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Template with this name already exists"
        )
    
    new_template = InterviewTemplate(**template_data.dict())
    db.add(new_template)
    db.commit()
    db.refresh(new_template)
    
    logger.info(f"✓ Template created: {new_template.id}")
    
    return InterviewTemplateResponse.from_orm(new_template)


# ============= Question Routes =============

@router.get("", response_model=List[QuestionResponse])
async def get_questions(
    template_id: int = None,
    category: str = None,
    is_active: bool = True,
    db: Session = Depends(get_db)
):
    """
    Get questions with optional filtering.
    
    Args:
        template_id: Filter by template ID
        category: Filter by category (HR, Technical, etc.)
        is_active: Filter by active status
        db: Database session
        
    Returns:
        List of questions
    """
    
    query = db.query(Question).filter(Question.is_active == is_active)
    
    if template_id:
        query = query.filter(Question.template_id == template_id)
    
    if category:
        query = query.filter(Question.category == category)
    
    questions = query.order_by(Question.order).all()
    
    return [QuestionResponse.from_orm(q) for q in questions]


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(question_id: int, db: Session = Depends(get_db)):
    """
    Get a specific question.
    
    Args:
        question_id: Question ID
        db: Database session
        
    Returns:
        Question details
    """
    
    question = db.query(Question).filter(Question.id == question_id).first()
    
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    return QuestionResponse.from_orm(question)


@router.post("", response_model=QuestionResponse, status_code=status.HTTP_201_CREATED)
async def create_question(
    question_data: QuestionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new question (admin only).
    
    Args:
        question_data: Question details
        current_user: Current user (must be admin)
        db: Database session
        
    Returns:
        Created question
    """
    
    # Check if template exists
    template = db.query(InterviewTemplate).filter(
        InterviewTemplate.id == question_data.template_id
    ).first()
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    new_question = Question(**question_data.dict())
    db.add(new_question)
    db.commit()
    db.refresh(new_question)
    
    logger.info(f"✓ Question created: {new_question.id}")
    
    return QuestionResponse.from_orm(new_question)


@router.put("/{question_id}", response_model=QuestionResponse)
async def update_question(
    question_id: int,
    question_update: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update a question.
    
    Args:
        question_id: Question ID
        question_update: Updated fields
        current_user: Current user
        db: Database session
        
    Returns:
        Updated question
    """
    
    question = db.query(Question).filter(Question.id == question_id).first()
    
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    # Update allowed fields
    allowed_fields = {"question_text", "difficulty", "time_limit", "is_active"}
    for field, value in question_update.items():
        if field in allowed_fields:
            setattr(question, field, value)
    
    db.commit()
    db.refresh(question)
    
    logger.info(f"✓ Question updated: {question_id}")
    
    return QuestionResponse.from_orm(question)


@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a question (soft delete).
    
    Args:
        question_id: Question ID
        current_user: Current user
        db: Database session
    """
    
    question = db.query(Question).filter(Question.id == question_id).first()
    
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    question.is_active = False
    db.commit()
    
    logger.info(f"✓ Question deleted: {question_id}")
