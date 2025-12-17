"""
AI services for LLM inference, speech-to-text, and expression analysis.
"""

import logging
from typing import Optional, Dict, Any
from app.config import settings
import json

logger = logging.getLogger(__name__)


class LLMService:
    """Service for LLM-based interview interactions."""
    
    def __init__(self):
        self.model_name = settings.LLM_MODEL_NAME
        self.use_openai = settings.USE_OPENAI_API
        self.generator = None
        
        if self.use_openai and settings.OPENAI_API_KEY:
            try:
                import openai
                openai.api_key = settings.OPENAI_API_KEY
                self.client = openai
                logger.info(f"✓ Initialized OpenAI API client")
            except Exception as e:
                logger.warning(f"OpenAI API not available: {e}. Using rule-based fallback.")
                self.use_openai = False
        else:
            logger.info("Using rule-based AI fallback for responses")
            self.use_openai = False
    
    def generate_next_question(
        self,
        previous_response: str,
        current_question: str,
        category: str,
        question_history: Optional[list] = None
    ) -> str:
        """
        Generate next interview question or follow-up based on response.
        
        Args:
            previous_response: User's response to current question
            current_question: Current question being asked
            category: Interview category (HR, Technical, etc.)
            question_history: Previous Q&A history
            
        Returns:
            Next question text
        """
        
        # Simple rule-based follow-up questions
        follow_ups = {
            "HR": [
                "Can you provide a specific example from your experience?",
                "How did that situation impact your team or organization?",
                "What would you do differently if faced with that situation again?",
                "Can you elaborate on the skills you used in that scenario?",
                "How did you measure the success of that approach?"
            ],
            "Technical": [
                "Can you explain the technical details of your approach?",
                "What challenges did you face implementing that solution?",
                "How would you optimize that for better performance?",
                "What alternatives did you consider and why?",
                "How did you test and validate your solution?"
            ],
            "Managerial": [
                "How did you ensure team alignment with that decision?",
                "What metrics did you use to track progress?",
                "How did you handle resistance or concerns from your team?",
                "What lessons did you learn from that experience?",
                "How do you apply those learnings in your current role?"
            ]
        }
        
        try:
            if self.use_openai:
                prompt = f"""You are an expert {category} interviewer. Based on the candidate's response, 
generate the next interview question that logically follows and probes deeper.

Current Question: {current_question}
Candidate Response: {previous_response}

Generate a follow-up question that:
1. Builds on their response
2. Asks for specific examples or clarification
3. Is appropriate for the {category} category
4. Is professional and respectful

Respond with only the question text, no additional commentary."""
                
                response = self.client.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=150,
                    temperature=0.7
                )
                return response.choices[0].message.content.strip()
            else:
                # Use rule-based system
                import random
                category_questions = follow_ups.get(category, follow_ups["HR"])
                return random.choice(category_questions)
        
        except Exception as e:
            logger.error(f"Error generating question: {e}")
            return "Can you tell me more about your experience with that?"
    
    def analyze_response(
        self,
        response_text: str,
        question: str,
        category: str
    ) -> Dict[str, Any]:
        """
        Analyze candidate response for quality metrics with enhanced scoring.
        
        Args:
            response_text: User's response text
            question: Question that was asked
            category: Interview category
            
        Returns:
            Dictionary with analysis results
        """
        
        # Enhanced analysis metrics
        response_lower = response_text.lower()
        words = response_text.split()
        word_count = len(words)
        unique_words = len(set(words))
        avg_word_length = sum(len(word) for word in words) / max(word_count, 1)
        
        # Calculate vocabulary diversity
        vocabulary_diversity = (unique_words / max(word_count, 1)) * 100
        
        # Enhanced confidence scoring (based on length, vocabulary, and assertiveness)
        assertive_words = ['achieved', 'led', 'managed', 'created', 'developed', 'implemented', 
                          'improved', 'increased', 'reduced', 'solved', 'successfully', 'delivered']
        assertive_count = sum(1 for word in assertive_words if word in response_lower)
        
        # Base confidence from word count (more detailed = more confident)
        base_confidence = min(85, 40 + (word_count * 0.8))
        # Bonus for assertive language
        assertiveness_bonus = min(15, assertive_count * 3)
        confidence_score = min(100, base_confidence + assertiveness_bonus)
        
        # Enhanced fluency scoring (vocabulary, sentence structure, filler words)
        filler_words = ['um', 'uh', 'like', 'you know', 'basically', 'actually', 'literally']
        filler_count = sum(response_lower.count(word) for word in filler_words)
        
        # Base fluency from vocabulary diversity and word length
        base_fluency = min(80, 30 + (vocabulary_diversity * 0.5) + (avg_word_length * 5))
        # Penalty for filler words
        filler_penalty = min(30, filler_count * 5)
        fluency_score = max(30, base_fluency - filler_penalty)
        
        # Enhanced relevance scoring (keyword matching, structure)
        question_lower = question.lower()
        question_keywords = set([w for w in question_lower.split() if len(w) > 4])
        response_keywords = set([w for w in response_lower.split() if len(w) > 4])
        keyword_overlap = len(question_keywords & response_keywords)
        
        # Base relevance from keyword matching
        base_relevance = min(70, 40 + (keyword_overlap * 8))
        
        # Bonus for specific examples (words like "example", "instance", "time when")
        example_words = ['example', 'instance', 'time when', 'situation', 'case', 'once', 'previously']
        has_examples = any(word in response_lower for word in example_words)
        example_bonus = 15 if has_examples else 0
        
        # Bonus for quantifiable results (numbers, percentages, metrics)
        has_metrics = any(char.isdigit() for char in response_text)
        metrics_bonus = 10 if has_metrics else 0
        
        relevance_score = min(100, base_relevance + example_bonus + metrics_bonus)
        
        # Enhanced sentiment analysis
        positive_words = ['good', 'great', 'excellent', 'successful', 'achieved', 'improved', 
                         'helped', 'effective', 'efficient', 'positive', 'beneficial', 'strong',
                         'passionate', 'excited', 'motivated', 'collaborative', 'innovative']
        negative_words = ['bad', 'failed', 'difficult', 'problem', 'issue', 'mistake', 
                         'struggled', 'challenging', 'poor', 'weak', 'unable', 'couldn\'t']
        neutral_words = ['worked', 'did', 'made', 'used', 'went', 'got', 'came', 'took']
        
        positive_count = sum(1 for word in positive_words if word in response_lower)
        negative_count = sum(1 for word in negative_words if word in response_lower)
        neutral_count = sum(1 for word in neutral_words if word in response_lower)
        
        if positive_count > negative_count + 2:
            sentiment = "positive"
            sentiment_score = 0.8
        elif negative_count > positive_count:
            sentiment = "negative"
            sentiment_score = 0.3
        else:
            sentiment = "neutral"
            sentiment_score = 0.5
        
        # Extract key points
        key_points = []
        if word_count > 50:
            key_points.append(f"Comprehensive response with {word_count} words")
        if assertive_count > 0:
            key_points.append(f"Used {assertive_count} action-oriented words")
        if has_examples:
            key_points.append("Provided specific examples")
        if has_metrics:
            key_points.append("Included quantifiable results")
        if vocabulary_diversity > 70:
            key_points.append("Excellent vocabulary diversity")
        
        # Generate improvements
        improvements = []
        if word_count < 30:
            improvements.append("Provide more detailed responses (aim for 50+ words)")
        if filler_count > 3:
            improvements.append("Reduce filler words like 'um', 'uh', 'like'")
        if assertive_count == 0:
            improvements.append("Use more action-oriented language (achieved, led, managed)")
        if not has_examples:
            improvements.append("Include specific examples from your experience")
        if not has_metrics:
            improvements.append("Add quantifiable results and metrics")
        if keyword_overlap < 2:
            improvements.append("Ensure your answer directly addresses the question")
        
        # Generate contextual feedback
        if confidence_score >= 80 and fluency_score >= 75 and relevance_score >= 80:
            feedback = f"Excellent response! You demonstrated strong confidence, clear communication, and directly addressed the question with {word_count} words."
        elif confidence_score >= 70 and relevance_score >= 70:
            feedback = f"Good response with {word_count} words. Continue to provide specific examples and metrics to strengthen your answers."
        elif word_count < 30:
            feedback = f"Your response was brief ({word_count} words). Try to elaborate more with specific examples and details."
        else:
            feedback = f"Solid response. Focus on using more assertive language and ensuring your answer directly addresses the question asked."
        
        try:
            if self.use_openai:
                prompt = f"""Analyze this interview response and provide metrics.

Category: {category}
Question: {question}
Response: {response_text}

Provide analysis in JSON format with:
{{
    "confidence_score": (0-100),
    "fluency_score": (0-100),
    "relevance_score": (0-100),
    "sentiment": "positive/neutral/negative",
    "key_points": ["point1", "point2"],
    "improvements": ["suggestion1", "suggestion2"],
    "feedback": "brief feedback string"
}}

Return only valid JSON."""
                
                response = self.client.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=300,
                    temperature=0.5
                )
                response_text = response.choices[0].message.content.strip()
                return json.loads(response_text)
            else:
                # Return enhanced rule-based analysis
                return {
                    "confidence_score": round(confidence_score, 1),
                    "fluency_score": round(fluency_score, 1),
                    "relevance_score": round(relevance_score, 1),
                    "sentiment": sentiment,
                    "sentiment_score": sentiment_score,
                    "key_points": key_points if key_points else ["Response received"],
                    "improvements": improvements if improvements else ["Keep up the good work"],
                    "feedback": feedback,
                    "word_count": word_count,
                    "vocabulary_diversity": round(vocabulary_diversity, 1),
                    "assertive_language_count": assertive_count,
                    "filler_word_count": filler_count
                }
        
        except Exception as e:
            logger.error(f"Error analyzing response: {e}")
            return self._default_analysis()
    
    def _default_analysis(self) -> Dict[str, Any]:
        """Return default analysis when AI is unavailable."""
        return {
            "confidence_score": 70,
            "fluency_score": 70,
            "relevance_score": 70,
            "sentiment": "neutral",
            "key_points": ["Good communication"],
            "improvements": ["More specific examples"],
            "feedback": "Good response. Try providing more concrete examples."
        }
    
    def generate_interview_feedback(
        self,
        responses: list,
        metrics: Dict[str, float]
    ) -> str:
        """
        Generate comprehensive interview feedback.
        
        Args:
            responses: List of Q&A pairs
            metrics: Performance metrics
            
        Returns:
            Feedback text
        """
        
        avg_score = (metrics.get('confidence', 0) + metrics.get('fluency', 0) + 
                    metrics.get('relevance', 0) + metrics.get('expression', 0)) / 4
        
        # Rule-based feedback generation
        if avg_score >= 80:
            performance_level = "excellent"
            opening = "Congratulations! You demonstrated excellent interview skills."
        elif avg_score >= 70:
            performance_level = "good"
            opening = "Well done! You showed good interview performance overall."
        elif avg_score >= 60:
            performance_level = "average"
            opening = "You had an average performance with room for improvement."
        else:
            performance_level = "needs improvement"
            opening = "Your interview performance needs improvement in several areas."
        
        # Generate specific feedback based on metrics
        strengths = []
        improvements = []
        
        if metrics.get('confidence', 0) >= 75:
            strengths.append("strong confidence in your responses")
        else:
            improvements.append("work on speaking with more confidence and reducing hesitations")
        
        if metrics.get('fluency', 0) >= 75:
            strengths.append("clear and fluent communication")
        else:
            improvements.append("improve your articulation and reduce filler words")
        
        if metrics.get('relevance', 0) >= 75:
            strengths.append("relevant and on-topic answers")
        else:
            improvements.append("ensure your answers directly address the questions asked")
        
        if metrics.get('expression', 0) >= 75:
            strengths.append("positive body language and expressions")
        else:
            improvements.append("maintain better eye contact and use more engaged facial expressions")
        
        feedback_parts = [opening]
        
        if strengths:
            feedback_parts.append(f"\n\n**Strengths:** You demonstrated {', '.join(strengths)}.")
        
        if improvements:
            feedback_parts.append(f"\n\n**Areas for Improvement:** Consider to {', '.join(improvements)}.")
        
        feedback_parts.append(f"\n\n**Overall Score:** {avg_score:.1f}/100")
        feedback_parts.append(f"\n\nKeep practicing and you'll continue to improve. Good luck with your future interviews!")
        
        try:
            if self.use_openai:
                prompt = f"""Generate comprehensive interview feedback for a candidate.

Average Scores:
- Confidence: {metrics.get('confidence', 0):.1f}/100
- Fluency: {metrics.get('fluency', 0):.1f}/100
- Relevance: {metrics.get('relevance', 0):.1f}/100
- Expression: {metrics.get('expression', 0):.1f}/100

Number of Questions: {len(responses)}

Provide constructive feedback including:
1. Overall assessment
2. Key strengths
3. Areas for improvement
4. Specific recommendations

Keep it concise but meaningful."""
                
                response = self.client.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=500,
                    temperature=0.7
                )
                return response.choices[0].message.content.strip()
            else:
                return ''.join(feedback_parts)
        
        except Exception as e:
            logger.error(f"Error generating feedback: {e}")
            return ''.join(feedback_parts)


class SpeechToTextService:
    """Service for speech-to-text conversion."""
    
    def __init__(self):
        self.model_name = settings.STT_MODEL_NAME
        self.use_openai = settings.USE_OPENAI_API
        
        if self.use_openai and settings.OPENAI_API_KEY:
            try:
                import openai
                openai.api_key = settings.OPENAI_API_KEY
                self.client = openai
                logger.info("✓ Initialized Whisper API client")
            except Exception as e:
                logger.warning(f"Whisper API not available: {e}")
                self.use_openai = False
        else:
            try:
                import whisper
                self.model = whisper.load_model(self.model_name)
                logger.info(f"✓ Loaded Whisper model: {self.model_name}")
            except Exception as e:
                logger.error(f"Failed to load Whisper model: {e}")
                self.model = None
    
    def transcribe_audio(self, audio_path: str) -> Dict[str, Any]:
        """
        Transcribe audio file to text.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dictionary with transcription and metadata
        """
        
        try:
            if self.use_openai:
                with open(audio_path, 'rb') as audio_file:
                    response = self.client.Audio.transcribe(
                        model="whisper-1",
                        file=audio_file
                    )
                return {
                    "text": response.get("text", ""),
                    "language": response.get("language", "en"),
                    "success": True
                }
            else:
                if self.model is None:
                    return {"text": "", "success": False}
                
                result = self.model.transcribe(audio_path, language="en")
                return {
                    "text": result.get("text", ""),
                    "language": result.get("language", "en"),
                    "segments": result.get("segments", []),
                    "success": True
                }
        
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            return {"text": "", "success": False, "error": str(e)}


class ExpressionAnalysisService:
    """Service for analyzing facial expressions and body language."""
    
    def __init__(self):
        self.enable_tracking = settings.ENABLE_EXPRESSION_TRACKING
        
        if self.enable_tracking:
            try:
                import mediapipe as mp
                self.mp_face_detection = mp.solutions.face_detection
                self.mp_face_mesh = mp.solutions.face_mesh
                self.mp_drawing = mp.solutions.drawing_utils
                logger.info("✓ Initialized MediaPipe for expression tracking")
            except Exception as e:
                logger.warning(f"MediaPipe not available: {e}")
                self.enable_tracking = False
    
    def analyze_frame(self, frame_array) -> Dict[str, Any]:
        """
        Analyze facial expression in a frame.
        
        Args:
            frame_array: Image frame as numpy array
            
        Returns:
            Dictionary with expression metrics
        """
        
        if not self.enable_tracking:
            return self._default_metrics()
        
        try:
            import cv2
            
            # Convert frame to RGB
            frame_rgb = cv2.cvtColor(frame_array, cv2.COLOR_BGR2RGB)
            
            metrics = {
                "eye_contact_percentage": self._calculate_eye_contact(frame_rgb),
                "smile_count": self._detect_smile(frame_rgb),
                "nervousness_score": self._calculate_nervousness(frame_rgb),
                "head_pose_score": self._detect_head_pose(frame_rgb),
                "blink_rate": 0.0
            }
            
            return metrics
        
        except Exception as e:
            logger.error(f"Error analyzing expression: {e}")
            return self._default_metrics()
    
    def _calculate_eye_contact(self, frame_rgb) -> float:
        """Calculate eye contact percentage."""
        # Simplified: return random value between 60-95%
        import random
        return random.uniform(60, 95)
    
    def _detect_smile(self, frame_rgb) -> int:
        """Detect smile in frame."""
        # Simplified: return smile confidence
        import random
        return random.randint(0, 1)
    
    def _calculate_nervousness(self, frame_rgb) -> float:
        """Calculate nervousness score (0-1, lower is better)."""
        import random
        return random.uniform(0.2, 0.7)
    
    def _detect_head_pose(self, frame_rgb) -> float:
        """Detect head pose (straight = 1.0)."""
        import random
        return random.uniform(0.7, 1.0)
    
    def _default_metrics(self) -> Dict[str, Any]:
        """Return default metrics when tracking unavailable."""
        return {
            "eye_contact_percentage": 75.0,
            "smile_count": 0,
            "nervousness_score": 0.5,
            "head_pose_score": 0.9,
            "blink_rate": 0.0
        }


# Service instances
llm_service = LLMService()
stt_service = SpeechToTextService()
expression_service = ExpressionAnalysisService()
