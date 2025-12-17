"""
Script to populate the database with interview questions from questions.json
Run this script to initialize the database with default questions.

Usage: python populate_questions.py
"""

import json
import sys
from pathlib import Path

# Add the backend directory to the path
sys.path.append(str(Path(__file__).parent))

from app.database import SessionLocal, init_db
from app.models import InterviewTemplate, Question

def load_questions_from_json():
    """Load questions from JSON file."""
    json_path = Path(__file__).parent.parent / "config" / "questions.json"
    
    if not json_path.exists():
        print(f"❌ Questions file not found: {json_path}")
        sys.exit(1)
    
    with open(json_path, "r") as f:
        data = json.load(f)
    
    return data


def populate_database():
    """Populate database with templates and questions."""
    
    # Initialize database
    print("📊 Initializing database...")
    init_db()
    
    # Load questions data
    print("📖 Loading questions from JSON...")
    questions_data = load_questions_from_json()
    
    db = SessionLocal()
    
    try:
        templates = questions_data.get("templates", [])
        
        print(f"\n✨ Found {len(templates)} templates to populate\n")
        
        for template_data in templates:
            # Check if template already exists
            existing_template = db.query(InterviewTemplate).filter(
                InterviewTemplate.name == template_data["name"]
            ).first()
            
            if existing_template:
                print(f"⚠️  Template '{template_data['name']}' already exists. Skipping...")
                continue
            
            # Create template
            template = InterviewTemplate(
                name=template_data["name"],
                description=template_data.get("description", ""),
                question_count=template_data.get("question_count", 5),
                total_time=template_data.get("total_time", 600),
                is_active=True
            )
            
            db.add(template)
            db.flush()  # Get template ID
            
            print(f"✓ Created template: {template.name} (ID: {template.id})")
            
            # Add questions for this template
            questions = template_data.get("questions", [])
            question_count = 0
            
            for question_data in questions:
                question = Question(
                    template_id=template.id,
                    category=question_data.get("category", template.name),
                    question_text=question_data["question_text"],
                    difficulty=question_data.get("difficulty", "medium"),
                    order=question_data.get("order", 1),
                    time_limit=question_data.get("time_limit", 120),
                    follow_up_enabled=question_data.get("follow_up_enabled", True),
                    is_active=True
                )
                
                db.add(question)
                question_count += 1
            
            print(f"  → Added {question_count} questions")
        
        # Commit all changes
        db.commit()
        
        print("\n✅ Database populated successfully!")
        print("\nSummary:")
        
        # Show summary
        templates = db.query(InterviewTemplate).all()
        for template in templates:
            question_count = db.query(Question).filter(
                Question.template_id == template.id
            ).count()
            print(f"  • {template.name}: {question_count} questions")
        
    except Exception as e:
        print(f"\n❌ Error populating database: {e}")
        db.rollback()
        raise
    
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("  Interview Insight AI - Database Population Script")
    print("=" * 60)
    populate_database()
    print("\n" + "=" * 60)
    print("✨ You can now start using the interview system!")
    print("=" * 60 + "\n")
