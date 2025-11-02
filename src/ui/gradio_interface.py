"""
Academic Python Tutor - Single Page Full-Screen Interface
Professional academic theme with merged dashboard and learning functionality.
"""

import gradio as gr
from typing import List, Tuple, Optional, Dict, Any
import uuid
import json
from datetime import datetime

from src.services.session_manager import session_manager
from src.models.data_models import SkillLevel
from src.utils.logger import get_logger

logger = get_logger(__name__)


class AcademicTutorInterface:
    """Academic-style single-page interface for the AI Python Tutor."""
    
    def __init__(self):
        """Initialize the interface."""
        self.current_session_id = None
        self.current_learner_id = None
        self.current_user_email = None
        self.current_user_name = None
        self.current_skill_level = None
        logger.info("Academic Tutor Interface initialized")
    
    def login_user(
        self,
        email: str,
        name: str,
        skill_level: str,
        session_state: dict
    ) -> Tuple[str, str, str, str, str, str, str, str, dict, str, str, str, str]:
        """
        Login or register a user by email.
        
        Returns:
            Tuple of (status_message, user_info, session_info, lesson_content, exercise_prompt, progress_info, empty_code, empty_question, session_state, progress_bar_html, completion_stats, performance_metrics, calendar_html)
        """
        if not email or not email.strip():
            return "⚠️ Please enter your email address.", "", "", "", "", "", "", "", session_state, "", "", "", ""
        
        # Basic email validation
        if "@" not in email or "." not in email.split("@")[-1]:
            return "⚠️ Please enter a valid email address.", "", "", "", "", "", "", "", session_state, "", "", "", ""
        
        if not name or not name.strip():
            return "⚠️ Please enter your name.", "", "", "", "", "", "", "", session_state, "", "", "", ""
        
        try:
            # Map skill level string to enum
            skill_map = {
                "Beginner": SkillLevel.BEGINNER,
                "Intermediate": SkillLevel.INTERMEDIATE,
                "Advanced": SkillLevel.ADVANCED
            }
            skill = skill_map.get(skill_level, SkillLevel.BEGINNER)
            
            # Get or create learner by email
            learner_data = session_manager.get_or_create_learner_by_email(
                email=email.strip(),
                name=name.strip(),
                skill_level=skill,
                learning_goal="Data Science with Python"
            )
            
            # Create new session
            session = session_manager.start_session(
                learner_id=learner_data['learner_id'],
                skill_level=skill
            )
            
            logger.info(f"✅ Session created successfully: {session.session_id}")
            logger.info(f"✅ Current user: {learner_data['name']} ({learner_data['learner_id']})")
            
            # Update session state
            session_state.update({
                'session_id': session.session_id,
                'learner_id': learner_data['learner_id'],
                'user_name': learner_data['name'],
                'user_email': email.strip(),
                'skill_level': learner_data['skill_level'],
                'current_day': learner_data.get('current_learning_day', 1)
            })
            
            # Get learning progress
            progress = session_manager.get_learning_progress(learner_data['learner_id'])
            
            # Start first lesson
            lesson_data = session_manager.start_lesson(
                session_id=session.session_id
            )
            
            status_msg = f"🎉 Welcome, {learner_data['name']}! Ready to learn Python?"
            
            user_info = f"""
            **Student:** {learner_data['name']}  
            **Email:** {email}  
            **Level:** {learner_data['skill_level'].title()}  
            **Session:** {session.session_id[:8]}...
            """
            
            session_info = f"Active Session | Started: {datetime.now().strftime('%H:%M')}"
            
            lesson_content = f"""
            ## 📚 Day {lesson_data.get('day', 1)}: {lesson_data['topic_name']}
            
            **Learning Objectives:**
            {chr(10).join([f"• {obj}" for obj in lesson_data.get('objectives', [])])}
            
            {lesson_data['lesson_content']}
            """
            
            exercise_prompt = lesson_data.get('exercise_prompt', '')
            
            progress_info = f"""
            **Progress Summary:**
            - Lessons Completed: {progress.get('total_lessons_completed', 0)}
            - Current Streak: {learner_data['current_streak_days']} days
            - Total Sessions: {progress.get('total_sessions', 0)}
            """
            
            # Update progress display
            progress_bar_html, completion_stats, performance_metrics, calendar_html = self.update_progress_display(session_state)
            
            logger.info(f"User logged in: {learner_data['name']} ({email})")
            return status_msg, user_info, session_info, lesson_content, exercise_prompt, progress_info, "", "", session_state, progress_bar_html, completion_stats, performance_metrics, calendar_html
        
        except Exception as e:
            logger.error(f"Error logging in user: {e}", exc_info=True)
            return f"❌ Error: {str(e)}", "", "", "", "", "", "", "", session_state, "", "", "", ""
    
    def switch_user(self) -> Tuple[str, str, str, str, str, str, str, str, str, str]:
        """Switch to a different user (logout current user)"""
        self.current_session_id = None
        self.current_learner_id = None
        self.current_user_email = None
        self.current_user_name = None
        self.current_skill_level = None
        
        return "", "", "", "", "", "", "", "", "", ""  # Clear all fields
    
    def ask_question(
        self,
        question: str,
        chat_history: List[Dict[str, str]],
        session_state: dict
    ) -> Tuple[List[Dict[str, str]], str]:
        """
        Ask the tutor a question.
        
        Returns:
            Tuple of (updated_chat_history, empty_string)
        """
        if not session_state.get('session_id'):
            logger.warning(f"❌ No session ID found when asking question: {question[:50]}...")
            logger.warning(f"❌ Current session state: {session_state}")
            return chat_history + [{"role": "user", "content": question}, {"role": "assistant", "content": "⚠️ Please login first!"}], ""
        
        if not question or not question.strip():
            return chat_history, ""
        
        try:
            logger.info(f"🤔 Handling question from {session_state.get('user_name', 'Unknown')}: {question[:50]}...")
            logger.info(f"🔍 Using session ID: {session_state.get('session_id')}")
            
            answer = session_manager.handle_question(
                session_id=session_state['session_id'],
                question=question
            )
            
            chat_history.append({"role": "user", "content": question})
            chat_history.append({"role": "assistant", "content": answer})
            
            logger.info(f"Answered question: {question[:50]}...")
            return chat_history, ""
        
        except Exception as e:
            logger.error(f"Error handling question: {e}", exc_info=True)
            chat_history.append({"role": "user", "content": question})
            chat_history.append({"role": "assistant", "content": f"❌ Error: {str(e)}"})
            return chat_history, ""
    
    def submit_code(
        self,
        code: str,
        chat_history: List[Dict[str, str]],
        session_state: dict
    ) -> Tuple[List[Dict[str, str]], str]:
        """
        Submit code for evaluation.
        
        Returns:
            Tuple of (updated_chat_history, feedback_summary)
        """
        if not session_state.get('session_id'):
            return chat_history + [{"role": "assistant", "content": "⚠️ Please login first!"}], ""
        
        if not code or not code.strip():
            return chat_history + [{"role": "assistant", "content": "⚠️ Please write some code first!"}], ""
        
        try:
            result = session_manager.submit_code(
                session_id=session_state['session_id'],
                code=code
            )
            
            # Format feedback
            feedback_msg = f"""
            💻 **Code Evaluation:**
            
            **Score:** {result.score}/100
            **Status:** {'✅ Correct!' if result.is_passing else '❌ Needs improvement'}
            
            **Feedback:**
            {result.feedback}
            
            **Execution Result:**
            ```
            {result.execution_result.output}
            ```
            """
            
            if result.execution_result.errors:
                feedback_msg += f"\n**Error:**\n```\n{result.execution_result.errors}\n```"
            
            chat_history.append({"role": "user", "content": f"```python\n{code}\n```"})
            chat_history.append({"role": "assistant", "content": feedback_msg})
            
            feedback_summary = f"Score: {result.score}/100 | {'✅ Passed' if result.is_passing else '❌ Needs Work'}"
            
            logger.info(f"Code submitted and evaluated. Score: {result.score}")
            return chat_history, feedback_summary
        
        except Exception as e:
            logger.error(f"Error submitting code: {e}", exc_info=True)
            chat_history.append({"role": "user", "content": f"```python\n{code}\n```"})
            chat_history.append({"role": "assistant", "content": f"❌ Error: {str(e)}"})
            return chat_history, f"Error: {str(e)}"
    
    def get_hint(
        self,
        code: str,
        exercise_prompt: str,
        session_state: dict
    ) -> str:
        """Get a hint for the current exercise"""
        if not session_state.get('session_id'):
            return "⚠️ Please login first!"
        
        try:
            from src.agents.teacher_agent import teacher_agent
            
            # Get hint from teacher agent
            hint = teacher_agent.provide_hint(
                exercise=exercise_prompt or "Practice the concepts from this lesson",
                learner_code=code if code and code.strip() else None,
                hint_level=1
            )
            
            return f"💡 **Hint:**\n\n{hint}"
        except Exception as e:
            logger.error(f"Error getting hint: {e}", exc_info=True)
            return f"❌ Error getting hint: {str(e)}"
    
    def start_new_lesson(
        self,
        topic: str,
        chat_history: List[Dict[str, str]],
        session_state: dict
    ) -> Tuple[List[Dict[str, str]], str, str]:
        """
        Start a new lesson (advance to next day in curriculum).
        
        Returns:
            Tuple of (updated_chat_history, lesson_content, exercise_prompt)
        """
        if not session_state.get('session_id'):
            return chat_history + [{"role": "assistant", "content": "⚠️ Please login first!"}], "", ""
        
        try:
            # Start next lesson in the 30-day curriculum
            lesson_data = session_manager.start_lesson(
                session_id=session_state['session_id']
            )
            
            # Format lesson content
            lesson_content = f"""
            ## 📚 Day {lesson_data.get('day', 1)}: {lesson_data['topic_name']}
            
            **Learning Objectives:**
            {chr(10).join([f"• {obj}" for obj in lesson_data.get('objectives', [])])}
            
            {lesson_data['lesson_content']}
            """
            
            # Get exercise if available
            exercise_prompt = lesson_data.get('exercise_prompt', '')
            
            chat_history.append({
                "role": "assistant", 
                "content": f"🎯 Starting Day {lesson_data.get('day', 1)}: **{lesson_data['topic_name']}**\n\n{lesson_content}"
            })
            
            logger.info(f"Started lesson: {lesson_data['topic_name']}")
            return chat_history, lesson_content, exercise_prompt
        
        except Exception as e:
            logger.error(f"Error starting lesson: {e}", exc_info=True)
            chat_history.append({"role": "assistant", "content": f"❌ Error: {str(e)}"})
            return chat_history, "", ""
    
    def get_learning_progress(self, session_state: dict) -> str:
        """Get user's learning progress"""
        if not session_state.get('learner_id'):
            return "Please login to view your learning progress."
        
        try:
            progress = session_manager.get_learning_progress(session_state['learner_id'])
            suggestions = session_manager.suggest_next_topics(session_state['learner_id'], "beginner")
            
            progress_text = f"""
## 📊 Learning Progress for {session_state.get('user_name', 'User')}

**Total Lessons Started:** {progress.get('total_lessons', 0)}
**Completed Lessons:** {progress.get('completed_lessons', 0)}
**Completion Rate:** {progress.get('completion_rate', 0):.1f}%
**Average Score:** {progress.get('average_score', 0):.1f}/100
**Learning Streak:** {progress.get('learning_streak', 0)} days

### 🎯 Suggested Next Topics:
"""
            
            if suggestions:
                for suggestion in suggestions[:5]:  # Show top 5 suggestions
                    topic = suggestion.get('topic', 'Unknown topic')
                    reason = suggestion.get('reason', 'Continue learning')
                    progress_text += f"\n- **{topic}**: {reason}"
            else:
                progress_text += "\nContinue with your current lesson!"
            
            return progress_text
        
        except Exception as e:
            logger.error(f"Error getting learning progress: {e}", exc_info=True)
            return f"❌ Error retrieving progress: {str(e)}"
    
    def navigate_lesson(self, direction: str, session_state: dict) -> Tuple[str, str, dict, gr.update, gr.update]:
        """
        Navigate to next/previous lesson.
        
        Args:
            direction: "next", "previous", or day number as string
            session_state: Current session state
        
        Returns:
            Tuple of (lesson_content, exercise_prompt, session_state, prev_button_update, next_button_update)
        """
        if not session_state.get('session_id'):
            return "⚠️ Please login first!", "", session_state, gr.update(), gr.update()
        
        try:
            current_day = session_state.get('current_day', 1)
            
            if direction == "next":
                target_day = min(current_day + 1, 30)
            elif direction == "previous":
                target_day = max(current_day - 1, 1)
            else:  # direct navigation
                target_day = int(direction)
            
            lesson_data = session_manager.navigate_to_lesson(
                session_id=session_state['session_id'],
                target_day=target_day,
                is_review=False
            )
            
            session_state['current_day'] = target_day
            
            # Format lesson content
            lesson_content = f"""
            ## 📚 Day {target_day}: {lesson_data['topic_name']}
            
            **🎯 Learning Objectives:**
            {chr(10).join([f"✨ {obj}" for obj in lesson_data.get('objectives', [])])}
            
            **📖 Lesson Content:**
            {lesson_data['lesson_content']}
            
            **🚀 Ready to Practice?**
            Scroll down to try the coding exercise!
            """
            
            # Update navigation buttons state
            prev_disabled = target_day == 1
            next_disabled = target_day == 30
            
            logger.info(f"📍 Navigated to Day {target_day}")
            
            return (
                lesson_content,
                lesson_data.get('exercise_prompt', ''),
                session_state,
                gr.update(interactive=not prev_disabled),
                gr.update(interactive=not next_disabled)
            )
        
        except Exception as e:
            logger.error(f"Error navigating lesson: {e}", exc_info=True)
            return f"❌ Error: {str(e)}", "", session_state, gr.update(), gr.update()
    
    def jump_to_day(self, day_number: int, session_state: dict, is_review: bool = False) -> Tuple[str, str, dict]:
        """
        Jump to specific day from dropdown.
        
        Args:
            day_number: Day number (1-30)
            session_state: Current session state
            is_review: Whether this is review mode
        
        Returns:
            Tuple of (lesson_content, exercise_prompt, session_state)
        """
        if not session_state.get('session_id'):
            return "⚠️ Please login first!", "", session_state
        
        try:
            lesson_data = session_manager.navigate_to_lesson(
                session_id=session_state['session_id'],
                target_day=day_number,
                is_review=is_review
            )
            
            session_state['current_day'] = day_number
            
            mode_indicator = " (REVIEW MODE)" if is_review else ""
            
            lesson_content = f"""
            ## 📚 Day {day_number}: {lesson_data['topic_name']}{mode_indicator}
            
            **🎯 Learning Objectives:**
            {chr(10).join([f"✨ {obj}" for obj in lesson_data.get('objectives', [])])}
            
            **📖 Lesson Content:**
            {lesson_data['lesson_content']}
            
            **🚀 Ready to Practice?**
            Scroll down to try the coding exercise!
            """
            
            logger.info(f"📍 Jumped to Day {day_number} (review={is_review})")
            
            return (
                lesson_content,
                lesson_data.get('exercise_prompt', ''),
                session_state
            )
        
        except Exception as e:
            logger.error(f"Error jumping to day: {e}", exc_info=True)
            return f"❌ Error: {str(e)}", "", session_state
    
    def update_progress_display(self, session_state: dict) -> Tuple[str, str, str, str]:
        """
        Generate visual progress display.
        
        Args:
            session_state: Current session state
        
        Returns:
            Tuple of (progress_bar_html, completion_stats, performance_metrics, calendar_html)
        """
        if not session_state.get('learner_id'):
            return "Please login to view progress", "", "", ""
        
        try:
            progress = session_manager.get_progress_summary(session_state['learner_id'])
            
            # Progress bar HTML
            progress_bar_html = f"""
            <div style="width: 100%; background: #e5e7eb; border-radius: 10px; padding: 3px;">
                <div style="width: {progress['completion_percentage']}%; background: linear-gradient(90deg, #1e3a8a 0%, #3b82f6 100%); 
                            height: 30px; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold;">
                    {progress['completion_percentage']:.1f}%
                </div>
            </div>
            <p style="text-align: center; margin-top: 10px; color: #1e3a8a;">
                <strong>{progress['completed_days']}</strong> of <strong>{progress['total_days']}</strong> days completed
            </p>
            """
            
            # Completion stats
            completion_stats = f"""
            - **Current Day:** Day {progress['current_day']}/30
            - **Completed Lessons:** {progress['completed_days']}
            - **Topics Mastered:** {progress['topics_mastered']}
            - **Current Streak:** {progress.get('current_streak_days', 0)} days
            """
            
            # Performance metrics
            performance_metrics = f"""
            - **Average Quiz Score:** {progress['avg_quiz_score']:.1f}%
            - **Average Code Grade:** {progress['avg_code_score']:.1f}/100
            - **Overall Performance:** {self._get_grade(progress['avg_code_score'])}
            """
            
            # Calendar view
            calendar_html = self._generate_calendar_view(session_state['learner_id'])
            
            return progress_bar_html, completion_stats, performance_metrics, calendar_html
        
        except Exception as e:
            logger.error(f"Error updating progress display: {e}", exc_info=True)
            return f"❌ Error: {str(e)}", "", "", ""
    
    def _generate_calendar_view(self, learner_id: str) -> str:
        """Generate 30-day calendar with completion status."""
        try:
            from src.models.database import get_db_session, LearnerDB
            import json
            
            db = get_db_session()
            try:
                learner = db.query(LearnerDB).filter_by(learner_id=learner_id).first()
                if not learner:
                    return "Learner not found"
                
                completion_status = json.loads(learner.lesson_completion_status or '{}')
                
                html = '<div style="display: grid; grid-template-columns: repeat(6, 1fr); gap: 10px; margin-top: 20px;">'
                
                for day in range(1, 31):
                    status = completion_status.get(str(day), {})
                    is_complete = status.get('completed', False)
                    is_current = day == learner.current_learning_day
                    
                    bg_color = '#10b981' if is_complete else '#e5e7eb'
                    border = '3px solid #1e3a8a' if is_current else 'none'
                    
                    score_text = f"<br><small>{status.get('code_score', 0):.0f}%</small>" if is_complete else ""
                    
                    html += f"""
                    <div style="background: {bg_color}; padding: 15px; border-radius: 8px; text-align: center; 
                                border: {border}; color: {'white' if is_complete else '#6b7280'};">
                        <strong>Day {day}</strong>{score_text}
                    </div>
                    """
                
                html += '</div>'
                return html
                
            finally:
                db.close()
                
        except Exception as e:
            logger.error(f"Error generating calendar view: {e}", exc_info=True)
            return f"❌ Error: {str(e)}"
    
    def _get_grade(self, score: float) -> str:
        """Convert score to letter grade."""
        if score >= 90:
            return "A+ (Excellent!)"
        elif score >= 80:
            return "A (Great!)"
        elif score >= 70:
            return "B (Good!)"
        elif score >= 60:
            return "C (Needs improvement)"
        else:
            return "D (Keep practicing!)"
    
    def continue_to_next_lesson(
        self,
        chat_history: List[Dict[str, str]],
        session_state: dict
    ) -> Tuple[List[Dict[str, str]], str, str, dict, gr.update, gr.update]:
        """
        Continue to the next lesson with state management.
        
        Returns:
            Tuple of (updated_chat_history, lesson_content, exercise_prompt, session_state, prev_button_update, next_button_update)
        """
        if not session_state.get('session_id'):
            return chat_history + [{"role": "assistant", "content": "⚠️ Please login first!"}], "", "", session_state, gr.update(), gr.update()
        
        try:
            current_day = session_state.get('current_day', 1)
            target_day = min(current_day + 1, 30)
            
            lesson_data = session_manager.navigate_to_lesson(
                session_id=session_state['session_id'],
                target_day=target_day,
                is_review=False
            )
            
            session_state['current_day'] = target_day
            
            # Format lesson with engaging message
            lesson_content = f"""
            ## Day {target_day}: {lesson_data['topic_name']}
            
            **Learning Objectives:**
            {chr(10).join([f"✨ {obj}" for obj in lesson_data.get('objectives', [])])}
            
            {lesson_data['lesson_content']}
            """
            
            chat_history.append({
                "role": "assistant",
                "content": f"Great progress! Let's move to Day {target_day}! {lesson_content}"
            })
            
            # Update button states
            prev_enabled = target_day > 1
            next_enabled = target_day < 30
            
            logger.info(f"Continued to Day {target_day}")
            
            return (
                chat_history,
                lesson_content,
                lesson_data.get('exercise_prompt', ''),
                session_state,
                gr.update(interactive=prev_enabled),
                gr.update(interactive=next_enabled)
            )
        
        except Exception as e:
            logger.error(f"Error continuing to next lesson: {e}", exc_info=True)
            chat_history.append({"role": "assistant", "content": f"❌ Error: {str(e)}"})
            return chat_history, "", "", session_state, gr.update(), gr.update()
    
    def create_interface(self) -> gr.Blocks:
        """Create the academic single-page Gradio interface."""
        
        with gr.Blocks(
            title="AI Python Professor - Academic Learning Platform",
            theme=gr.themes.Soft(
                primary_hue="blue",
                secondary_hue="slate",
                neutral_hue="slate",
                font=["Inter", "sans-serif"]
            ),
            css="""
            .gradio-container {
                max-width: 100% !important;
                padding: 0 !important;
                height: 100vh !important;
                overflow-y: auto !important;
            }
            .main-container {
                max-width: 1400px;
                margin: 0 auto;
                padding: 20px;
                background: #ffffff;
                min-height: 100vh;
            }
            .header-section {
                background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
                color: white;
                padding: 30px;
                border-radius: 15px;
                margin-bottom: 30px;
                text-align: center;
                box-shadow: 0 8px 32px rgba(30, 58, 138, 0.3);
                position: relative;
                overflow: hidden;
            }
            .header-section::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="rgba(255,255,255,0.1)"/><circle cx="75" cy="75" r="1" fill="rgba(255,255,255,0.1)"/><circle cx="50" cy="10" r="0.5" fill="rgba(255,255,255,0.05)"/><circle cx="10" cy="60" r="0.5" fill="rgba(255,255,255,0.05)"/><circle cx="90" cy="40" r="0.5" fill="rgba(255,255,255,0.05)"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>');
                opacity: 0.3;
            }
            .header-title {
                font-size: 2.5em;
                font-weight: bold;
                margin: 0 0 10px 0;
                color: white;
                position: relative;
                z-index: 1;
                text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
            }
            .header-subtitle {
                font-size: 1.2em;
                margin: 0;
                color: rgba(255, 255, 255, 0.9);
                position: relative;
                z-index: 1;
                text-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
            }
            .login-section {
                background: #f8fafc;
                border: 2px solid #e2e8f0;
                border-radius: 15px;
                padding: 30px;
                margin-bottom: 30px;
            }
            .login-title {
                color: #1e3a8a;
                font-size: 1.8em;
                font-weight: bold;
                margin-bottom: 20px;
                text-align: center;
            }
            .user-info-section {
                background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%);
                border: 1px solid #cbd5e1;
                border-radius: 12px;
                padding: 25px;
                margin-bottom: 30px;
            }
            .user-info-title {
                color: #1e3a8a;
                font-size: 1.5em;
                font-weight: bold;
                margin-bottom: 15px;
            }
            .learning-section {
                background: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 15px;
                padding: 30px;
                margin-bottom: 30px;
                box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
                position: relative;
            }
            .learning-section::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 4px;
                background: linear-gradient(90deg, #1e3a8a 0%, #3b82f6 50%, #1e3a8a 100%);
                border-radius: 15px 15px 0 0;
            }
            .section-title {
                color: #1e3a8a;
                font-size: 1.6em;
                font-weight: bold;
                margin-bottom: 20px;
                border-bottom: 3px solid #3b82f6;
                padding-bottom: 10px;
            }
            .chat-container {
                background: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
                padding: 20px;
                margin-bottom: 20px;
            }
            .code-section {
                background: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
                padding: 20px;
                margin-bottom: 20px;
            }
            .progress-section {
                background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
                border: 1px solid #0ea5e9;
                border-radius: 12px;
                padding: 20px;
                margin-bottom: 20px;
            }
            .academic-button {
                background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
                border: none;
                border-radius: 8px;
                color: white;
                padding: 12px 24px;
                font-weight: 600;
                font-size: 1em;
                box-shadow: 0 4px 12px rgba(30, 58, 138, 0.3);
                transition: all 0.3s ease;
            }
            .academic-button:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(30, 58, 138, 0.4);
            }
            .secondary-button {
                background: #64748b;
                border: none;
                border-radius: 8px;
                color: white;
                padding: 10px 20px;
                font-weight: 500;
                transition: all 0.3s ease;
            }
            .secondary-button:hover {
                background: #475569;
                transform: translateY(-1px);
            }
            .input-field {
                background: #ffffff !important;
                border: 2px solid #e2e8f0 !important;
                border-radius: 8px !important;
                color: #1e293b !important;
            }
            .input-field:focus {
                border-color: #3b82f6 !important;
                box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
            }
            .text-display {
                background: #f8fafc !important;
                border: 1px solid #e2e8f0 !important;
                border-radius: 8px !important;
                color: #1e293b !important;
                font-family: 'Inter', sans-serif !important;
            }
            .markdown-content {
                color: #1e293b !important;
                line-height: 1.6 !important;
            }
            .status-indicator {
                display: inline-block;
                width: 12px;
                height: 12px;
                border-radius: 50%;
                margin-right: 8px;
            }
            .status-online { background: #10b981; }
            .status-learning { background: #f59e0b; }
            .status-idle { background: #6b7280; }
            .footer-section {
                background: #f8fafc;
                border-top: 1px solid #e2e8f0;
                padding: 20px;
                text-align: center;
                color: #64748b;
                margin-top: 30px;
            }
            @media (max-width: 1200px) {
                .main-container {
                    max-width: 100%;
                    padding: 15px;
                }
                .header-title {
                    font-size: 2em;
                }
                .header-subtitle {
                    font-size: 1em;
                }
            }
            @media (max-width: 768px) {
                .main-container {
                    padding: 10px;
                }
                .header-section {
                    padding: 20px;
                }
                .header-title {
                    font-size: 1.8em;
                }
                .learning-section {
                    padding: 20px;
                }
            }
            """
        ) as demo:
            
            # Main container
            with gr.Column(elem_classes=["main-container"]):
                
                # State management for session persistence
                session_state = gr.State({
                    'session_id': None,
                    'learner_id': None,
                    'user_name': None,
                    'user_email': None,
                    'skill_level': None
                })
                
                # Header
                gr.HTML("""
                <div class="header-section">
                    <h1 class="header-title">👨‍🏫 AI Python Professor</h1>
                    <p class="header-subtitle">Academic Learning Platform with Intelligent Tutoring</p>
                </div>
                """)
                
                # Login Section
                with gr.Group(elem_classes=["login-section"], visible=True) as login_section:
                    gr.HTML('<h2 class="login-title">🔐 Student Login</h2>')
                    
                    with gr.Row():
                        with gr.Column(scale=2):
                            gr.Markdown("""
                            **Welcome to the AI Python Professor!**  
                            Enter your details to start your personalized learning journey.
                            """)
                            
                            with gr.Row():
                                email_input = gr.Textbox(
                                    label="📧 Email Address",
                                    placeholder="student@university.edu",
                                    elem_classes=["input-field"],
                                    info="Used to save your progress across sessions"
                                )
                                name_input = gr.Textbox(
                                    label="👤 Full Name",
                                    placeholder="Enter your name",
                                    elem_classes=["input-field"]
                                )
                            
                            skill_input = gr.Radio(
                                choices=["Beginner", "Intermediate", "Advanced"],
                                label="🎯 Skill Level",
                                value="Beginner",
                                info="We'll adapt lessons to your level"
                            )
                            
                            with gr.Row():
                                login_btn = gr.Button(
                                    "🚀 Start Learning Session",
                                    variant="primary",
                                    elem_classes=["academic-button"]
                                )
                                switch_user_btn = gr.Button(
                                    "🔄 Switch User",
                                    variant="secondary",
                                    elem_classes=["secondary-button"]
                                )
                        
                        with gr.Column(scale=1):
                            gr.Markdown("### 📊 Session Status")
                            status_message = gr.Markdown("Not logged in", elem_classes=["text-display"])
                            user_info_display = gr.Markdown("", elem_classes=["text-display"])
                            session_info_display = gr.Textbox(
                                label="Session Info",
                                interactive=False,
                                elem_classes=["text-display"],
                                max_lines=2
                            )
                
                # Main Learning Interface (hidden initially)
                with gr.Group(elem_classes=["learning-section"], visible=False) as main_section:
                    
                    # User Info Header
                    with gr.Row(elem_classes=["user-info-section"]):
                        with gr.Column(scale=3):
                            gr.HTML('<h3 class="user-info-title">👤 Student Dashboard</h3>')
                            user_dashboard = gr.Markdown("", elem_classes=["text-display"])
                        with gr.Column(scale=1):
                            logout_btn = gr.Button(
                                "🔄 Switch User",
                                variant="secondary",
                                elem_classes=["secondary-button"]
                            )
                    
                    # Learning Content
                    with gr.Row():
                        # Left Column - Chat and Questions
                        with gr.Column(scale=3):
                            gr.HTML('<h3 class="section-title">💬 Interactive Learning</h3>')
                            
                            # Chat Interface
                            chatbot = gr.Chatbot(
                                label="AI Professor Chat",
                                height=350,
                                show_copy_button=True,
                                type="messages",
                                elem_classes=["chat-container"],
                                avatar_images=(None, "👨‍🏫")
                            )
                            
                            # Question Input
                            with gr.Row():
                                question_input = gr.Textbox(
                                    label="Ask your professor",
                                    placeholder="Type your question here...",
                                    scale=4,
                                    elem_classes=["input-field"]
                                )
                                ask_btn = gr.Button("Ask", scale=1, elem_classes=["academic-button"])
                            
                            # New Lesson Section
                            gr.HTML('<h4 style="color: #1e3a8a; margin-top: 20px;">📚 Start New Lesson</h4>')
                            with gr.Row():
                                topic_input = gr.Textbox(
                                    label="Topic (optional)",
                                    placeholder="e.g., 'Python lists', 'Data visualization'",
                                    scale=3,
                                    elem_classes=["input-field"]
                                )
                                start_lesson_btn = gr.Button(
                                    "🎓 Start Lesson",
                                    scale=1,
                                    elem_classes=["academic-button"]
                                )
                        
                        # Right Column - Code Editor and Progress
                        with gr.Column(scale=2):
                            # Code Editor Section
                            gr.HTML('<h3 class="section-title">💻 Code Practice</h3>')
                            
                            code_editor = gr.Code(
                                label="Write your Python code here",
                                language="python",
                                lines=12,
                                elem_classes=["code-section"]
                            )
                            
                            with gr.Row():
                                submit_code_btn = gr.Button(
                                    "🚀 Submit Code",
                                    variant="primary",
                                    elem_classes=["academic-button"]
                                )
                                hint_btn = gr.Button(
                                    "💡 Get Hint",
                                    variant="secondary",
                                    elem_classes=["secondary-button"]
                                )
                            
                            # Next Lesson Button
                            with gr.Row():
                                next_lesson_btn = gr.Button(
                                    "➡️ Continue to Next Lesson",
                                    variant="primary",
                                    elem_classes=["academic-button"],
                                    visible=False
                                )
                            
                            # Code Feedback
                            code_feedback = gr.Markdown(
                                "Submit code to get feedback",
                                elem_classes=["text-display"]
                            )
                            
                            # Progress Section
                            gr.HTML('<h3 class="section-title">📊 Learning Progress</h3>')
                            
                            progress_display = gr.Markdown(
                                "Login to view progress",
                                elem_classes=["text-display"]
                            )
                            
                            progress_btn = gr.Button(
                                "📈 Refresh Progress",
                                variant="secondary",
                                elem_classes=["secondary-button"]
                            )
                    
                    # Lesson Content Display
                    gr.HTML('<h3 class="section-title">📖 Current Lesson</h3>')
                    lesson_display = gr.Markdown(
                        "Start a lesson to see content here",
                        elem_classes=["text-display"]
                    )
                    
                    # Navigation Controls
                    with gr.Row():
                        prev_lesson_btn = gr.Button(
                            "← Previous Lesson",
                            variant="secondary",
                            interactive=True,
                            scale=1,
                            elem_classes=["secondary-button"]
                        )
                        
                        next_lesson_btn = gr.Button(
                            "Continue to Next Lesson →",
                            variant="primary",
                            interactive=True,
                            scale=1,
                            elem_classes=["academic-button"]
                        )
                    
                    # Progress Tracking Section
                    with gr.Accordion("📊 My Learning Progress", open=False):
                        with gr.Row():
                            # Progress bar
                            progress_bar = gr.HTML()
                            
                        with gr.Row():
                            with gr.Column():
                                gr.Markdown("### Completion Status")
                                completion_stats = gr.Markdown()
                            
                            with gr.Column():
                                gr.Markdown("### Performance Metrics")
                                performance_metrics = gr.Markdown()
                        
                        # Calendar view of completed days
                        gr.Markdown("### 30-Day Journey")
                        calendar_view = gr.HTML()
                        
                        # Lesson selector dropdown
                        with gr.Row():
                            day_selector = gr.Dropdown(
                                choices=[(f"Day {i}", i) for i in range(1, 31)],
                                label="Jump to Lesson",
                                interactive=True,
                                elem_classes=["input-field"]
                            )
                            review_mode_checkbox = gr.Checkbox(label="Review Mode (don't update progress)")
                            go_to_day_btn = gr.Button("Go", variant="secondary", elem_classes=["secondary-button"])
                    
                    # Exercise Section
                    gr.HTML('<h3 class="section-title">💡 Current Exercise</h3>')
                    exercise_display = gr.Textbox(
                        label="Exercise Prompt",
                        interactive=False,
                        elem_classes=["text-display"],
                        max_lines=4
                    )
                
                # Footer
                gr.HTML("""
                <div class="footer-section">
                    <p>🚀 Powered by AI • Vector Database • RAG Technology • Personalized Learning</p>
                </div>
                """)
            
            # Event handlers
            login_btn.click(
                fn=self.login_user,
                inputs=[email_input, name_input, skill_input, session_state],
                outputs=[
                    status_message, user_info_display, session_info_display, 
                    lesson_display, exercise_display, progress_display, 
                    code_editor, question_input, session_state,
                    progress_bar, completion_stats, performance_metrics, calendar_view
                ]
            ).then(
                lambda: (gr.update(visible=False), gr.update(visible=True)),
                outputs=[login_section, main_section]
            )
            
            switch_user_btn.click(
                fn=self.switch_user,
                inputs=[],
                outputs=[
                    email_input, name_input, skill_input, user_info_display, 
                    session_info_display, status_message, lesson_display, 
                    exercise_display, progress_display, code_editor
                ]
            ).then(
                lambda: (gr.update(visible=True), gr.update(visible=False)),
                outputs=[login_section, main_section]
            )
            
            logout_btn.click(
                fn=self.switch_user,
                inputs=[],
                outputs=[
                    email_input, name_input, skill_input, user_info_display, 
                    session_info_display, status_message, lesson_display, 
                    exercise_display, progress_display, code_editor
                ]
            ).then(
                lambda: (gr.update(visible=True), gr.update(visible=False)),
                outputs=[login_section, main_section]
            )
            
            ask_btn.click(
                fn=self.ask_question,
                inputs=[question_input, chatbot, session_state],
                outputs=[chatbot, question_input]
            )
            
            question_input.submit(
                fn=self.ask_question,
                inputs=[question_input, chatbot, session_state],
                outputs=[chatbot, question_input]
            )
            
            submit_code_btn.click(
                fn=self.submit_code,
                inputs=[code_editor, chatbot, session_state],
                outputs=[chatbot, code_feedback]
            )
            
            hint_btn.click(
                fn=self.get_hint,
                inputs=[code_editor, exercise_display, session_state],
                outputs=[code_feedback]
            )
            
            start_lesson_btn.click(
                fn=self.start_new_lesson,
                inputs=[topic_input, chatbot, session_state],
                outputs=[chatbot, lesson_display, exercise_display]
            )
            
            next_lesson_btn.click(
                fn=self.continue_to_next_lesson,
                inputs=[chatbot, session_state],
                outputs=[chatbot, lesson_display, exercise_display, session_state, prev_lesson_btn, next_lesson_btn]
            )
            
            # Navigation event handlers
            prev_lesson_btn.click(
                fn=lambda state: self.navigate_lesson("previous", state),
                inputs=[session_state],
                outputs=[lesson_display, exercise_display, session_state, prev_lesson_btn, next_lesson_btn]
            )
            
            # Jump to day functionality
            go_to_day_btn.click(
                fn=self.jump_to_day,
                inputs=[day_selector, session_state, review_mode_checkbox],
                outputs=[lesson_display, exercise_display, session_state]
            )
            
            # Progress display update
            progress_btn.click(
                fn=self.update_progress_display,
                inputs=[session_state],
                outputs=[progress_bar, completion_stats, performance_metrics, calendar_view]
            )
        
        return demo


def create_interface() -> gr.Blocks:
    """
    Create and return the academic single-page Gradio interface.
    
    Returns:
        Gradio Blocks interface
    """
    interface = AcademicTutorInterface()
    return interface.create_interface()


__all__ = ['AcademicTutorInterface', 'create_interface']