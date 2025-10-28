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
        skill_level: str
    ) -> Tuple[str, str, str, str, str, str, str, str]:
        """
        Login or register a user by email.
        
        Returns:
            Tuple of (status_message, user_info, session_info, lesson_content, exercise_prompt, progress_info, empty_code, empty_question)
        """
        if not email or not email.strip():
            return "⚠️ Please enter your email address.", "", "", "", "", "", "", ""
        
        if not name or not name.strip():
            return "⚠️ Please enter your name.", "", "", "", "", "", "", ""
        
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
            
            # Store current user info
            self.current_user_email = email.strip()
            self.current_user_name = learner_data['name']
            self.current_skill_level = learner_data['skill_level']
            self.current_learner_id = learner_data['learner_id']
            
            # Create new session
            session = session_manager.start_session(
                learner_id=learner_data['learner_id'],
                skill_level=skill
            )
            self.current_session_id = session.session_id
            
            # Get learning progress
            progress = session_manager.get_learning_progress(learner_data['learner_id'])
            
            # Start first lesson
            lesson_data = session_manager.start_lesson(
                session_id=self.current_session_id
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
            
            logger.info(f"User logged in: {learner_data['name']} ({email})")
            return status_msg, user_info, session_info, lesson_content, exercise_prompt, progress_info, "", ""
        
        except Exception as e:
            logger.error(f"Error logging in user: {e}", exc_info=True)
            return f"❌ Error: {str(e)}", "", "", "", "", "", "", ""
    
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
        chat_history: List[Dict[str, str]]
    ) -> Tuple[List[Dict[str, str]], str]:
        """
        Ask the tutor a question.
        
        Returns:
            Tuple of (updated_chat_history, empty_string)
        """
        if not self.current_session_id:
            return chat_history + [{"role": "user", "content": question}, {"role": "assistant", "content": "⚠️ Please login first!"}], ""
        
        if not question or not question.strip():
            return chat_history, ""
        
        try:
            answer = session_manager.handle_question(
                session_id=self.current_session_id,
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
        chat_history: List[Dict[str, str]]
    ) -> Tuple[List[Dict[str, str]], str]:
        """
        Submit code for evaluation.
        
        Returns:
            Tuple of (updated_chat_history, feedback_summary)
        """
        if not self.current_session_id:
            return chat_history + [{"role": "assistant", "content": "⚠️ Please login first!"}], ""
        
        if not code or not code.strip():
            return chat_history + [{"role": "assistant", "content": "⚠️ Please write some code first!"}], ""
        
        try:
            result = session_manager.submit_code(
                session_id=self.current_session_id,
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
            
            if result.execution_result.error:
                feedback_msg += f"\n**Error:**\n```\n{result.execution_result.error}\n```"
            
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
    
    def start_new_lesson(
        self,
        topic: str,
        chat_history: List[Dict[str, str]]
    ) -> Tuple[List[Dict[str, str]], str, str]:
        """
        Start a new lesson (advance to next day in curriculum).
        
        Returns:
            Tuple of (updated_chat_history, lesson_content, exercise_prompt)
        """
        if not self.current_session_id:
            return chat_history + [{"role": "assistant", "content": "⚠️ Please login first!"}], "", ""
        
        try:
            # Start next lesson in the 30-day curriculum
            lesson_data = session_manager.start_lesson(
                session_id=self.current_session_id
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
    
    def get_learning_progress(self) -> str:
        """Get user's learning progress"""
        if not self.current_learner_id:
            return "Please login to view your learning progress."
        
        try:
            progress = session_manager.get_learning_progress(self.current_learner_id)
            suggestions = session_manager.suggest_next_topics(self.current_learner_id, "beginner")
            
            progress_text = f"""
            ## 📊 Learning Progress for {self.current_user_name}
            
            **Completed Lessons:** {progress.get('total_lessons_completed', 0)}
            **Current Streak:** {progress.get('current_streak_days', 0)} days
            **Total Sessions:** {progress.get('total_sessions', 0)}
            
            ### 🎯 Suggested Next Topics:
            """
            
            for suggestion in suggestions[:5]:  # Show top 5 suggestions
                progress_text += f"\n- **{suggestion['topic']}**: {suggestion['reason']}"
            
            return progress_text
        
        except Exception as e:
            logger.error(f"Error getting learning progress: {e}", exc_info=True)
            return f"❌ Error retrieving progress: {str(e)}"
    
    def continue_to_next_lesson(
        self,
        chat_history: List[Dict[str, str]]
    ) -> Tuple[List[Dict[str, str]], str, str, gr.update]:
        """
        Continue to the next lesson in the 30-day curriculum.
        
        Returns:
            Tuple of (updated_chat_history, lesson_content, exercise_prompt, button_update)
        """
        if not self.current_session_id:
            return chat_history + [{"role": "assistant", "content": "⚠️ Please login first!"}], "", "", gr.update()
        
        try:
            # Start next lesson in the 30-day curriculum
            lesson_data = session_manager.start_lesson(
                session_id=self.current_session_id
            )
            
            # Format lesson content with fun, engaging style
            lesson_content = f"""
            ## 🎉 Day {lesson_data.get('day', 1)}: {lesson_data['topic_name']}
            
            **🎯 What You'll Learn Today:**
            {chr(10).join([f"✨ {obj}" for obj in lesson_data.get('objectives', [])])}
            
            **📚 Let's Dive In!**
            {lesson_data['lesson_content']}
            
            **🚀 Ready to Practice?**
            Scroll down to try the coding exercise!
            """
            
            # Get exercise if available
            exercise_prompt = lesson_data.get('exercise_prompt', '')
            
            # Add fun, encouraging message
            fun_message = f"""
            🎊 **Awesome! Moving to Day {lesson_data.get('day', 1)}!** 🎊
            
            Great job completing the previous lesson! Now let's explore **{lesson_data['topic_name']}** together! 
            
            I'm excited to teach you this topic - it's going to be really useful for your Python journey! 
            
            {lesson_content}
            """
            
            chat_history.append({
                "role": "assistant", 
                "content": fun_message
            })
            
            # Show the next lesson button for the next lesson
            button_update = gr.update(visible=True)
            
            logger.info(f"Continued to lesson: {lesson_data['topic_name']}")
            return chat_history, lesson_content, exercise_prompt, button_update
        
        except Exception as e:
            logger.error(f"Error continuing to next lesson: {e}", exc_info=True)
            chat_history.append({"role": "assistant", "content": f"❌ Error: {str(e)}"})
            return chat_history, "", "", gr.update()
    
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
            }
            .main-container {
                max-width: 100%;
                margin: 0 auto;
                padding: 20px;
                background: #ffffff;
            }
            .header-section {
                background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
                color: white;
                padding: 30px;
                border-radius: 15px;
                margin-bottom: 30px;
                text-align: center;
                box-shadow: 0 8px 32px rgba(30, 58, 138, 0.3);
            }
            .header-title {
                font-size: 2.5em;
                font-weight: bold;
                margin: 0 0 10px 0;
                color: white;
            }
            .header-subtitle {
                font-size: 1.2em;
                margin: 0;
                color: rgba(255, 255, 255, 0.9);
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
            """
        ) as demo:
            
            # Main container
            with gr.Column(elem_classes=["main-container"]):
                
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
                        with gr.Column(scale=2):
                            gr.HTML('<h3 class="section-title">💬 Interactive Learning</h3>')
                            
                            # Chat Interface
                            chatbot = gr.Chatbot(
                                label="AI Professor Chat",
                                height=400,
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
                        with gr.Column(scale=1):
                            # Code Editor Section
                            gr.HTML('<h3 class="section-title">💻 Code Practice</h3>')
                            
                            code_editor = gr.Code(
                                label="Write your Python code here",
                                language="python",
                                lines=15,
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
                inputs=[email_input, name_input, skill_input],
                outputs=[
                    status_message, user_info_display, session_info_display, 
                    lesson_display, exercise_display, progress_display, 
                    code_editor, question_input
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
                inputs=[question_input, chatbot],
                outputs=[chatbot, question_input]
            )
            
            question_input.submit(
                fn=self.ask_question,
                inputs=[question_input, chatbot],
                outputs=[chatbot, question_input]
            )
            
            submit_code_btn.click(
                fn=self.submit_code,
                inputs=[code_editor, chatbot],
                outputs=[chatbot, code_feedback]
            )
            
            start_lesson_btn.click(
                fn=self.start_new_lesson,
                inputs=[topic_input, chatbot],
                outputs=[chatbot, lesson_display, exercise_display]
            )
            
            progress_btn.click(
                fn=self.get_learning_progress,
                inputs=[],
                outputs=[progress_display]
            )
            
            next_lesson_btn.click(
                fn=self.continue_to_next_lesson,
                inputs=[chatbot],
                outputs=[chatbot, lesson_display, exercise_display, next_lesson_btn]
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