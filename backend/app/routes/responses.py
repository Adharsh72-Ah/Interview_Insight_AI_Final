"""
Routes for capturing and analyzing interview responses.
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Interview, Response, Question
from app.schemas import ResponseCreate, ResponseDetail, ResponseUpdate
from app.auth import get_current_user
from app.services.ai_service import llm_service, expression_service
import logging
import json

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/{interview_id}/{question_id}", response_model=ResponseDetail, status_code=status.HTTP_201_CREATED)
async def submit_response(
    interview_id: str,
    question_id: int,
    response_data: ResponseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submit a response to an interview question.
    
    Args:
        interview_id: Interview ID
        question_id: Question ID
        response_data: Response details
        current_user: Current user
        db: Database session
        
    Returns:
        Created response with analysis
    """
    
    # Verify interview exists and belongs to user
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    # Verify question exists
    question = db.query(Question).filter(Question.id == question_id).first()
    
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    # Check if response already exists for this question
    existing_response = db.query(Response).filter(
        Response.interview_id == interview_id,
        Response.question_id == question_id
    ).first()
    
    if existing_response:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Response already submitted for this question"
        )
    
    # Analyze response
    analysis = llm_service.analyze_response(
        response_text=response_data.response_text,
        question=question.question_text,
        category=question.category
    )
    
    # Create response record
    new_response = Response(
        interview_id=interview_id,
        question_id=question_id,
        response_text=response_data.response_text,
        duration_seconds=response_data.duration_seconds,
        expression_metrics=response_data.expression_metrics.dict() if response_data.expression_metrics else None,
        confidence_score=analysis.get("confidence_score"),
        fluency_score=analysis.get("fluency_score"),
        relevance_score=analysis.get("relevance_score"),
        ai_feedback=analysis.get("feedback"),
        sentiment_score=0.5,  # Placeholder
        keywords_detected=analysis.get("key_points", [])
    )
    
    db.add(new_response)
    db.commit()
    db.refresh(new_response)
    
    logger.info(f"✓ Response submitted for interview {interview_id}, question {question_id}")
    
    return ResponseDetail.from_orm(new_response)


@router.get("/{interview_id}", response_model=list)
async def get_interview_responses(
    interview_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all responses for an interview.
    
    Args:
        interview_id: Interview ID
        current_user: Current user
        db: Database session
        
    Returns:
        List of responses
    """
    
    # Verify interview belongs to user
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    responses = db.query(Response).filter(
        Response.interview_id == interview_id
    ).order_by(Response.timestamp).all()
    
    return [ResponseDetail.from_orm(r) for r in responses]


@router.get("/{interview_id}/{response_id}", response_model=ResponseDetail)
async def get_response_detail(
    interview_id: str,
    response_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed response information.
    
    Args:
        interview_id: Interview ID
        response_id: Response ID
        current_user: Current user
        db: Database session
        
    Returns:
        Response details
    """
    
    # Verify interview belongs to user
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    response = db.query(Response).filter(
        Response.id == response_id,
        Response.interview_id == interview_id
    ).first()
    
    if not response:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Response not found"
        )
    
    return ResponseDetail.from_orm(response)


@router.put("/{response_id}", response_model=ResponseDetail)
async def update_response(
    response_id: str,
    response_update: ResponseUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update response with additional analysis (rarely used).
    
    Args:
        response_id: Response ID
        response_update: Updated fields
        current_user: Current user
        db: Database session
        
    Returns:
        Updated response
    """
    
    response = db.query(Response).filter(Response.id == response_id).first()
    
    if not response:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Response not found"
        )
    
    # Verify the response belongs to user's interview
    interview = db.query(Interview).filter(
        Interview.id == response.interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Update fields
    if response_update.confidence_score is not None:
        response.confidence_score = response_update.confidence_score
    if response_update.fluency_score is not None:
        response.fluency_score = response_update.fluency_score
    if response_update.relevance_score is not None:
        response.relevance_score = response_update.relevance_score
    if response_update.ai_feedback is not None:
        response.ai_feedback = response_update.ai_feedback
    
    db.commit()
    db.refresh(response)
    
    logger.info(f"✓ Response updated: {response_id}")
    
    return ResponseDetail.from_orm(response)


@router.post("/{interview_id}/analyze-audio")
async def analyze_audio_response(
    interview_id: str,
    question_id: int,
    audio_file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload and analyze audio response (speech-to-text + analysis).
    
    Args:
        interview_id: Interview ID
        question_id: Question ID
        audio_file: Audio file
        current_user: Current user
        db: Database session
        
    Returns:
        Analysis results
    """
    
    try:
        # Save audio file temporarily
        audio_path = f"/tmp/{audio_file.filename}"
        with open(audio_path, "wb") as f:
            content = await audio_file.read()
            f.write(content)
        
        # Transcribe audio
        from app.services.ai_service import stt_service
        transcription_result = stt_service.transcribe_audio(audio_path)
        
        if not transcription_result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to transcribe audio"
            )
        
        response_text = transcription_result.get("text", "")
        
        # Submit as regular response
        question = db.query(Question).filter(Question.id == question_id).first()
        if not question:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found"
            )
        
        # Analyze the transcribed text
        analysis = llm_service.analyze_response(
            response_text=response_text,
            question=question.question_text,
            category=question.category
        )
        
        return {
            "transcription": response_text,
            "analysis": analysis,
            "audio_duration": len(content) / 48000  # Rough estimate
        }
    
    except Exception as e:
        logger.error(f"Error analyzing audio: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing audio file"
        )
    
    finally:
        # Clean up temporary file
        import os
        if os.path.exists(audio_path):
            os.remove(audio_path)


@router.post("/{interview_id}/analyze-expression")
async def analyze_expression_frame(
    interview_id: str,
    frame_data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Analyze facial expression from frame (real-time).
    
    Args:
        interview_id: Interview ID
        frame_data: Base64 encoded frame
        current_user: Current user
        db: Database session
        
    Returns:
        Expression metrics
    """
    
    try:
        import base64
        import cv2
        import numpy as np
        
        # Decode frame
        frame_string = frame_data.get("frame")
        if not frame_string:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No frame data provided"
            )
        
        frame_bytes = base64.b64decode(frame_string)
        frame_array = np.frombuffer(frame_bytes, dtype=np.uint8)
        frame = cv2.imdecode(frame_array, cv2.IMREAD_COLOR)
        
        # Analyze expression
        metrics = expression_service.analyze_frame(frame)
        
        return {
            "expression_metrics": metrics,
            "timestamp": frame_data.get("timestamp")
        }
    
    except Exception as e:
        logger.error(f"Error analyzing expression: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error analyzing facial expression"
        )
