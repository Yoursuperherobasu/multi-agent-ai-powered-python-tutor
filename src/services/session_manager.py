"""
Session Manager - Manages learner sessions, state, and orchestrates agents.
Central coordinator for the teaching/learning workflow.
"""

import uuid
import json
from datetime import datetime
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session as DBSession

from src.models.data_models import (
    Session, SessionPhase, SkillLevel, Learner,
    SessionState, LessonContent, EvaluationResult
)
from src.models.database import (
    get_db_session, LearnerDB, SessionDB, ProgressDB,
    CodeSubmissionDB, ConversationDB, ChapterDB, LessonDB
)
from src.services.vector_store import vector_store_manager
from src.services.rag_service import get_rag_service
from src.utils.logger import get_logger

logger = get_logger(__name__)


class SessionManager:
    """
    Manages learning sessions and coordinates between agents.
    """
    
    def __init__(self):
        """Initialize session manager."""
        self.active_sessions: Dict[str, Session] = {}
        self.vector_store = vector_store_manager
        self.rag_service = get_rag_service()
        logger.info("Session Manager initialized")
    
    def get_or_create_learner_by_email(
        self,
        email: str,
        name: str,
        skill_level: SkillLevel,
        learning_goal: str = "General Python Programming"
    ) -> Dict[str, Any]:
        """Find or create learner by email and return serialized data"""
        db = get_db_session()
        try:
            learner = db.query(LearnerDB).filter_by(email=email).first()
            
            if not learner:
                learner_id = str(uuid.uuid4())
                learner = LearnerDB(
                    learner_id=learner_id,
                    email=email,
                    name=name,
                    skill_level=skill_level.value,
                    learning_goal=learning_goal,
                    vector_db_namespace=f"user_{learner_id}",
                    created_at=datetime.now(),
                    last_active=datetime.now()
                )
                db.add(learner)
                db.commit()
                logger.info(f"Created new learner: {learner_id} for email: {email}")
            else:
                # Update last active and name if changed
                learner.last_active = datetime.now()
                learner.name = name
                learner.skill_level = skill_level.value
                learner.learning_goal = learning_goal
                db.commit()
                logger.info(f"Updated existing learner: {learner.learner_id}")
            
            # Return serialized data to avoid detached instance issues
            return {
                'learner_id': learner.learner_id,
                'email': learner.email,
                'name': learner.name,
                'skill_level': learner.skill_level,
                'learning_goal': learner.learning_goal,
                'vector_db_namespace': learner.vector_db_namespace,
                'current_streak_days': learner.current_streak_days,
                'total_lessons_completed': learner.total_lessons_completed,
                'last_active': learner.last_active
            }
            
        except Exception as e:
            logger.error(f"Error managing learner by email: {e}", exc_info=True)
            db.rollback()
            raise
        finally:
            db.close()
    
    def start_session(
        self,
        learner_id: str,
        skill_level: SkillLevel,
        learning_goal: str = "General Python Programming"
    ) -> Session:
        """
        Start a new session for an existing learner.
        This is a convenience method that calls initialize_session.
        """
        # Get learner info from database
        db = get_db_session()
        try:
            learner_db = db.query(LearnerDB).filter_by(learner_id=learner_id).first()
            if not learner_db:
                raise ValueError(f"Learner {learner_id} not found")
            
            return self.initialize_session(
                learner_id=learner_id,
                name=learner_db.name,
                skill_level=skill_level,
                learning_goal=learning_goal
            )
        finally:
            db.close()
    
    def initialize_session(
        self,
        learner_id: str,
        name: str,
        skill_level: SkillLevel,
        learning_goal: str = "General Python Programming"
    ) -> Session:
        """
        Initialize a new learning session.
        
        Args:
            learner_id: Unique learner identifier
            name: Learner's name
            skill_level: Current skill level
            learning_goal: Learning objective
        
        Returns:
            New Session object
        """
        logger.info(f"Initializing session for learner: {learner_id}")
        
        db = get_db_session()
        
        try:
            # Check if learner exists
            learner_db = db.query(LearnerDB).filter_by(learner_id=learner_id).first()
            
            if not learner_db:
                # Create new learner
                learner_db = LearnerDB(
                    learner_id=learner_id,
                    name=name,
                    email=f"{learner_id}@temp.com",  # Temporary
                    skill_level=skill_level.value,
                    learning_goal=learning_goal,
                    created_at=datetime.now(),
                    last_active=datetime.now()
                )
                db.add(learner_db)
                logger.info(f"Created new learner: {learner_id}")
            else:
                # Update last active
                learner_db.last_active = datetime.now()
                learner_db.total_sessions += 1
            
            # Create new session
            session_id = str(uuid.uuid4())
            session_db = SessionDB(
                session_id=session_id,
                learner_id=learner_id,
                start_time=datetime.now(),
                current_phase='initialization',
                session_state=json.dumps({})
            )
            db.add(session_db)
            db.commit()
            
            # Create in-memory session
            session = Session(
                session_id=session_id,
                learner_id=learner_id,
                start_time=datetime.now(),
                current_phase=SessionPhase.INITIALIZATION
            )
            
            self.active_sessions[session_id] = session
            
            logger.info(f"Session initialized: {session_id}")
            return session
        
        except Exception as e:
            logger.error(f"Error initializing session: {e}", exc_info=True)
            db.rollback()
            raise
        finally:
            db.close()
    
    def get_completed_topics(self, learner_id: str) -> List[str]:
        """Get list of completed topics for a learner."""
        db = get_db_session()
        try:
            progress = db.query(ProgressDB).filter_by(
                learner_id=learner_id,
                status='completed'
            ).all()
            return [p.topic_id for p in progress]
        finally:
            db.close()
    
    def get_weak_topics(self, learner_id: str, threshold: int = 70) -> List[str]:
        """Get list of topics that need review (score < threshold)."""
        db = get_db_session()
        try:
            progress = db.query(ProgressDB).filter(
                ProgressDB.learner_id == learner_id,
                ProgressDB.mastery_score < threshold
            ).all()
            return [p.topic_id for p in progress]
        finally:
            db.close()
    
    def start_lesson(self, session_id: str) -> Dict[str, Any]:
        """
        Start a new lesson for the session using 30-day curriculum.
        
        Returns:
            Dict with lesson content and exercise
        """
        session = self.active_sessions.get(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")
        
        logger.info(f"Starting lesson for session: {session_id}")
        
        # Get learner's current day from database
        db = get_db_session()
        try:
            learner_db = db.query(LearnerDB).filter_by(learner_id=session.learner_id).first()
            if not learner_db:
                raise ValueError(f"Learner not found: {session.learner_id}")
            
            # Get current learning day (default to 1 if not set)
            current_day = getattr(learner_db, 'current_learning_day', 1)
            skill_level = SkillLevel(learner_db.skill_level) if learner_db else SkillLevel.BEGINNER
            
        finally:
            db.close()
        
        # Get lesson from 30-day curriculum
        from src.agents.curriculum_agent import curriculum_agent
        lesson_data = curriculum_agent.get_current_lesson(current_day)
        
        if not lesson_data:
            return {
                'status': 'completed',
                'message': "🎉 Congratulations! You've completed all 30 days of Python learning!"
            }
        
        # Generate lesson content using teacher agent
        from src.agents.teacher_agent import teacher_agent
        lesson = teacher_agent.create_interactive_lesson(
            topic=lesson_data['topic'],
            skill_level=skill_level,
            previous_topics=lesson_data.get('prerequisites', [])
        )
        
        # Update session state
        session.current_topic = lesson_data['topic']
        session.current_phase = SessionPhase.TEACHING
        session.current_lesson_id = lesson.get('lesson_id', f"day_{current_day}")
        
        # Store lesson in vector database
        if 'lesson_id' in lesson:
            # Convert examples to strings if they're dictionaries
            examples = lesson.get('examples', [])
            if examples and isinstance(examples[0], dict):
                examples_text = []
                for example in examples:
                    if isinstance(example, dict):
                        examples_text.append(f"{example.get('title', '')}: {example.get('code', '')}")
                    else:
                        examples_text.append(str(example))
                examples = examples_text
            
            # Convert exercises to list if it's a string
            exercises = lesson.get('exercise', {}).get('prompt', '')
            if isinstance(exercises, str):
                exercises = [exercises]
            
            vector_key = self.vector_store.store_lesson_content(
                lesson_id=lesson['lesson_id'],
                content=lesson.get('content', ''),
                examples=examples,
                exercises=exercises
            )
            lesson['vector_key'] = vector_key
        
        # Update learner's current day
        db = get_db_session()
        try:
            learner_db.current_learning_day = current_day
            db.commit()
        finally:
            db.close()
        
        logger.info(f"Started lesson for day {current_day}: {lesson_data['topic']}")
        
        return {
            'status': 'lesson',
            'day': current_day,
            'topic_name': lesson_data['topic'],
            'lesson_content': lesson.get('content', ''),
            'exercise_prompt': lesson.get('exercise', {}).get('prompt', ''),
            'objectives': lesson_data.get('objectives', []),
            'hints': lesson.get('hints', [])
        }
    
    def submit_code(
        self,
        session_id: str,
        code: str
    ) -> EvaluationResult:
        """
        Submit code for evaluation.
        
        Args:
            session_id: Session ID
            code: Submitted code
        
        Returns:
            EvaluationResult
        """
        session = self.active_sessions.get(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")
        
        if not session.current_topic:
            raise ValueError("No active topic")
        
        logger.info(f"Evaluating code submission for session: {session_id}")
        
        # Get topic info
        # Get topic from curriculum agent
        from src.agents.curriculum_agent import curriculum_agent
        topic = curriculum_agent.get_topic(session.current_topic)
        
        # Get skill level
        db = get_db_session()
        try:
            learner_db = db.query(LearnerDB).filter_by(learner_id=session.learner_id).first()
            skill_level = SkillLevel(learner_db.skill_level) if learner_db else SkillLevel.BEGINNER
        finally:
            db.close()
        
        # Get exercise prompt from session state (simplified for now)
        exercise_prompt = f"Practice exercise for {topic.get('topic', 'current lesson')}"
        
        # Evaluate code
        # Evaluate code using evaluator agent
        from src.agents.evaluator_agent import evaluator_agent
        result = evaluator_agent.evaluate(
            code=code,
            exercise_prompt=exercise_prompt,
            skill_level=skill_level,
            topic=topic.topic_name
        )
        
        # Store in vector DB instead of full text in SQL
        self.vector_store.store_code_submission(
            user_id=session.learner_id,
            lesson_id=session.current_topic or "general",
            code=code,
            feedback=result.feedback,
            score=result.score
        )
        
        # Save submission metadata to database
        self._save_submission(session, code, result)
        
        # Update progress if passing
        if result.is_passing:
            self._update_progress(session, result.score)
        
        # Update session
        session.current_phase = SessionPhase.EVALUATION
        session.add_message("user", f"[Code Submitted]\n```python\n{code}\n```")
        session.add_message("assistant", result.feedback)
        
        self._save_session_state(session)
        
        return result
    
    def handle_question(self, session_id: str, question: str) -> str:
        """
        Handle a learner's question using RAG - retrieves relevant past context.
        
        Args:
            session_id: Session ID
            question: Learner's question
        
        Returns:
            Answer text
        """
        session = self.active_sessions.get(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")
        
        logger.info(f"Handling question for session: {session_id}")
        
        # Use RAG to answer with context from vector DB
        answer = self.rag_service.answer_with_context(
            user_id=session.learner_id,
            question=question,
            current_lesson_id=session.current_topic
        )
        
        # Store this Q&A in vector DB for future reference
        self.vector_store.store_conversation(
            user_id=session.learner_id,
            lesson_id=session.current_topic or "general",
            conversation_history=[(question, answer)]
        )
        
        # Update session
        session.current_phase = SessionPhase.CHAT
        session.add_message("user", question)
        session.add_message("assistant", answer)
        
        self._save_session_state(session)
        
        return answer
    
    def load_lesson_for_review(self, user_id: str, lesson_id: str) -> Dict[str, Any]:
        """Recreate lesson from vectors"""
        try:
            return self.rag_service.recreate_session_from_vectors(
                user_id, lesson_id
            )
        except Exception as e:
            logger.error(f"Failed to load lesson for review: {e}")
            return {
                'lesson': {"content": "", "examples": [], "exercises": []},
                'conversations': [],
                'code_submissions': []
            }
    
    def get_learning_progress(self, user_id: str) -> Dict[str, Any]:
        """Get comprehensive learning progress summary"""
        try:
            return self.rag_service.get_learning_progress_summary(user_id)
        except Exception as e:
            logger.error(f"Failed to get learning progress: {e}")
            return {
                "total_lessons": 0,
                "completed_lessons": 0,
                "completion_rate": 0,
                "average_score": 0,
                "recent_topics": [],
                "learning_streak": 0
            }
    
    def suggest_next_topics(self, user_id: str, current_skill_level: str) -> List[Dict[str, Any]]:
        """Suggest next learning topics based on progress"""
        try:
            return self.rag_service.suggest_next_topics(user_id, current_skill_level)
        except Exception as e:
            logger.error(f"Failed to suggest next topics: {e}")
            return []
    
    def _save_submission(
        self,
        session: Session,
        code: str,
        result: EvaluationResult
    ):
        """Save code submission metadata to database (full content stored in vector DB)."""
        db = get_db_session()
        try:
            # Generate vector DB key for this submission
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            vector_db_key = f"{session.learner_id}_{session.current_topic}_{timestamp}"
            
            submission = CodeSubmissionDB(
                learner_id=session.learner_id,
                topic_id=session.current_topic,
                session_id=session.session_id,
                exercise_prompt=None,  # Stored in vector DB
                submitted_code=None,  # Stored in vector DB
                execution_result=json.dumps(result.execution_result.to_dict()),
                ai_feedback=None,  # Stored in vector DB
                score=result.score,
                is_correct=result.is_passing,
                execution_time=result.execution_result.execution_time,
                submitted_at=datetime.now(),
                vector_db_key=vector_db_key
            )
            db.add(submission)
            db.commit()
            logger.info(f"Saved code submission metadata: {submission.submission_id}")
        except Exception as e:
            logger.error(f"Error saving submission: {e}", exc_info=True)
            db.rollback()
        finally:
            db.close()
    
    def _update_progress(self, session: Session, score: int):
        """Update learner progress."""
        db = get_db_session()
        try:
            # Check if progress exists
            progress = db.query(ProgressDB).filter_by(
                learner_id=session.learner_id,
                topic_id=session.current_topic
            ).first()
            
            if progress:
                # Update existing
                progress.mastery_score = max(progress.mastery_score, score)
                progress.attempts += 1
                progress.last_attempt_date = datetime.now()
                if score >= 70:
                    progress.status = 'completed'
            else:
                # Create new
                progress = ProgressDB(
                    learner_id=session.learner_id,
                    topic_id=session.current_topic,
                    session_id=session.session_id,
                    mastery_score=score,
                    attempts=1,
                    first_attempt_date=datetime.now(),
                    last_attempt_date=datetime.now(),
                    status='completed' if score >= 70 else 'in_progress'
                )
                db.add(progress)
            
            db.commit()
            logger.info(f"Updated progress: {session.current_topic}, score={score}")
        except Exception as e:
            logger.error(f"Error updating progress: {e}", exc_info=True)
            db.rollback()
        finally:
            db.close()
    
    def _save_session_state(self, session: Session):
        """Save session state to database."""
        db = get_db_session()
        try:
            session_db = db.query(SessionDB).filter_by(session_id=session.session_id).first()
            if session_db:
                session_db.current_topic_id = session.current_topic
                session_db.current_phase = session.current_phase.value
                session_db.topics_covered = json.dumps(session.topics_covered)
                session_db.session_state = json.dumps(session.session_state)
                db.commit()
        except Exception as e:
            logger.error(f"Error saving session state: {e}", exc_info=True)
            db.rollback()
        finally:
            db.close()


# Global session manager instance
session_manager = SessionManager()


__all__ = ['SessionManager', 'session_manager']

