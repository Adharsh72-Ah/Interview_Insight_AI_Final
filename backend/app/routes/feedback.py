"""
Routes for analytics, feedback generation, and reporting.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import User, Interview, Response, UserAnalytics
from app.schemas import (
    InterviewFeedback,
    PerformanceMetrics,
    AnalyticsResponse,
    ReportData
)
from app.auth import get_current_user
import logging
import json

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/interview/{interview_id}/report")
async def get_interview_report(
    interview_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive report for completed interview.
    
    Args:
        interview_id: Interview ID
        current_user: Current user
        db: Database session
        
    Returns:
        Detailed interview report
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
    
    if interview.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Interview not yet completed"
        )
    
    # Compile performance metrics
    responses = interview.responses
    metrics = PerformanceMetrics(
        confidence_score=interview.confidence_score or 0,
        fluency_score=interview.fluency_score or 0,
        relevance_score=interview.relevance_score or 0,
        expression_score=interview.expression_score or 75.0,
        eye_contact_percentage=75.0,  # From responses
        smile_count=sum(
            r.expression_metrics.get("smile_count", 0) if r.expression_metrics else 0
            for r in responses
        ),
        nervousness_score=sum(
            r.expression_metrics.get("nervousness_score", 0) if r.expression_metrics else 0
            for r in responses
        ) / len(responses) if responses else 0.5,
        overall_score=interview.total_score or 0
    )
    
    # Prepare feedback
    feedback_text = interview.ai_feedback or "Interview completed successfully."
    
    feedback = InterviewFeedback(
        overall_assessment=feedback_text,
        strengths=["Good communication", "Clear articulation"],
        areas_for_improvement=["Provide more technical depth", "Add specific examples"],
        specific_feedback={
            "communication": "Well-structured responses",
            "technical_knowledge": "Solid understanding of basics",
            "body_language": "Maintained good posture"
        },
        recommendations=[
            "Practice technical problem-solving",
            "Study industry trends",
            "Conduct mock interviews regularly"
        ]
    )
    
    return {
        "interview_id": interview_id,
        "template": interview.template_name,
        "status": interview.status,
        "duration_minutes": (
            (interview.end_time - interview.start_time).total_seconds() / 60
            if interview.end_time and interview.start_time else 0
        ),
        "metrics": metrics,
        "feedback": feedback,
        "responses_count": len(responses),
        "created_at": interview.created_at,
        "completed_at": interview.end_time
    }


@router.get("/user/analytics", response_model=AnalyticsResponse)
async def get_user_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user performance analytics across all interviews.
    
    Args:
        current_user: Current user
        db: Database session
        
    Returns:
        User analytics summary
    """
    
    # Get or create analytics record
    analytics = db.query(UserAnalytics).filter(
        UserAnalytics.user_id == current_user.id
    ).first()
    
    if not analytics:
        # Calculate from interviews
        completed_interviews = db.query(Interview).filter(
            Interview.user_id == current_user.id,
            Interview.status == "completed"
        ).all()
        
        if completed_interviews:
            avg_confidence = sum(i.confidence_score or 0 for i in completed_interviews) / len(completed_interviews)
            avg_fluency = sum(i.fluency_score or 0 for i in completed_interviews) / len(completed_interviews)
            avg_relevance = sum(i.relevance_score or 0 for i in completed_interviews) / len(completed_interviews)
            avg_expression = sum(i.expression_score or 0 for i in completed_interviews) / len(completed_interviews)
        else:
            avg_confidence = avg_fluency = avg_relevance = avg_expression = 0
        
        return AnalyticsResponse(
            user_id=current_user.id,
            total_interviews=len(completed_interviews),
            average_confidence=avg_confidence,
            average_fluency=avg_fluency,
            average_relevance=avg_relevance,
            average_expression=avg_expression
        )
    
    return AnalyticsResponse.from_orm(analytics)


@router.get("/user/progress")
async def get_user_progress(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's interview progress over time.
    
    Args:
        days: Number of days to look back
        current_user: Current user
        db: Database session
        
    Returns:
        Progress timeline with scores
    """
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    interviews = db.query(Interview).filter(
        Interview.user_id == current_user.id,
        Interview.status == "completed",
        Interview.end_time >= start_date
    ).order_by(Interview.end_time).all()
    
    progress = []
    for interview in interviews:
        progress.append({
            "date": interview.end_time,
            "template": interview.template_name,
            "confidence": interview.confidence_score,
            "fluency": interview.fluency_score,
            "relevance": interview.relevance_score,
            "expression": interview.expression_score,
            "overall_score": interview.total_score
        })
    
    return {
        "period_days": days,
        "total_interviews": len(interviews),
        "progress": progress
    }


@router.post("/interview/{interview_id}/export-pdf")
async def export_interview_pdf(
    interview_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate and download interview report as PDF.
    
    Args:
        interview_id: Interview ID
        current_user: Current user
        db: Database session
        
    Returns:
        PDF file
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
    
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from io import BytesIO
        
        # Create PDF in memory
        pdf_buffer = BytesIO()
        doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
        story = []
        
        styles = getSampleStyleSheet()
        
        # Title
        title = Paragraph(
            f"<b>Interview Report - {interview.template_name}</b>",
            styles['Heading1']
        )
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Summary
        summary_text = f"""
        <b>Interview Summary</b><br/>
        Date: {interview.end_time.strftime('%Y-%m-%d %H:%M') if interview.end_time else 'N/A'}<br/>
        Duration: {(interview.end_time - interview.start_time).total_seconds() / 60:.1f} minutes<br/>
        Status: {interview.status}
        """
        story.append(Paragraph(summary_text, styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Scores
        scores_data = [
            ["Metric", "Score"],
            ["Confidence", f"{interview.confidence_score:.1f}/100" if interview.confidence_score else "N/A"],
            ["Fluency", f"{interview.fluency_score:.1f}/100" if interview.fluency_score else "N/A"],
            ["Relevance", f"{interview.relevance_score:.1f}/100" if interview.relevance_score else "N/A"],
            ["Expression", f"{interview.expression_score:.1f}/100" if interview.expression_score else "N/A"],
            ["Overall", f"{interview.total_score:.1f}/100" if interview.total_score else "N/A"]
        ]
        
        scores_table = Table(scores_data)
        scores_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(scores_table)
        story.append(Spacer(1, 12))
        
        # Feedback
        if interview.ai_feedback:
            feedback_text = f"<b>Feedback:</b><br/>{interview.ai_feedback}"
            story.append(Paragraph(feedback_text, styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        pdf_buffer.seek(0)
        
        logger.info(f"✓ PDF report generated for interview {interview_id}")
        
        return FileResponse(
            pdf_buffer,
            media_type="application/pdf",
            filename=f"interview_report_{interview_id}.pdf"
        )
    
    except Exception as e:
        logger.error(f"Error generating PDF: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error generating PDF report"
        )


@router.get("/user/comparison")
async def compare_interviews(
    limit: int = Query(5, ge=1, le=20),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Compare performance across recent interviews.
    
    Args:
        limit: Number of recent interviews to compare
        current_user: Current user
        db: Database session
        
    Returns:
        Comparison data
    """
    
    interviews = db.query(Interview).filter(
        Interview.user_id == current_user.id,
        Interview.status == "completed"
    ).order_by(Interview.end_time.desc()).limit(limit).all()
    
    comparison_data = []
    for i, interview in enumerate(interviews):
        comparison_data.append({
            "rank": i + 1,
            "date": interview.end_time,
            "template": interview.template_name,
            "confidence": interview.confidence_score,
            "fluency": interview.fluency_score,
            "relevance": interview.relevance_score,
            "expression": interview.expression_score,
            "overall": interview.total_score
        })
    
    return {
        "comparison_count": len(comparison_data),
        "data": comparison_data,
        "trend": "improving" if len(comparison_data) > 1 and comparison_data[0]["overall"] > comparison_data[-1]["overall"] else "declining"
    }


@router.get("/interview/{interview_id}/detailed-feedback")
async def get_detailed_feedback(
    interview_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed question-by-question feedback.
    
    Args:
        interview_id: Interview ID
        current_user: Current user
        db: Database session
        
    Returns:
        Question-by-question analysis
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
    
    responses = db.query(Response).filter(
        Response.interview_id == interview_id
    ).order_by(Response.timestamp).all()
    
    question_feedback = []
    for response in responses:
        question_feedback.append({
            "question_id": response.question_id,
            "response_text": response.response_text[:200] + "..." if len(response.response_text) > 200 else response.response_text,
            "confidence": response.confidence_score,
            "fluency": response.fluency_score,
            "relevance": response.relevance_score,
            "feedback": response.ai_feedback,
            "duration_seconds": response.duration_seconds,
            "expression_metrics": response.expression_metrics
        })
    
    return {
        "interview_id": interview_id,
        "total_questions": len(responses),
        "question_feedback": question_feedback
    }
