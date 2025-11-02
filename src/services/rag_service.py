"""
RAG Service for context-aware question answering using vector database.
Integrates with Google Gemini for generating responses with retrieved context.
"""

from typing import List, Dict, Any, Optional
import json

from langchain_google_genai import GoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.documents import Document

from src.config import settings
from src.services.vector_store import VectorStoreManager
from src.utils.logger import get_logger

logger = get_logger(__name__)


class RAGService:
    """RAG for answering questions using past context"""
    
    def __init__(self, vector_store: VectorStoreManager):
        self.vector_store = vector_store
        self.llm = GoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            temperature=0.7,
            google_api_key=settings.google_api_key
        )
        
        # Template for context-aware responses
        self.response_template = PromptTemplate(
            input_variables=["context", "question", "current_lesson"],
            template="""You are an expert Python tutor specializing in data science. 
            Answer the student's question using the provided context from their previous lessons and conversations.

            Current Lesson Context:
            {current_lesson}

            Relevant Context from Previous Learning:
            {context}

            Student's Question: {question}

            Instructions:
            1. Use the context to provide personalized answers based on their learning history
            2. Reference specific examples or concepts they've learned before
            3. If the question relates to code they've written before, reference it
            4. Provide clear, practical examples with code
            5. If you don't have enough context, ask clarifying questions
            6. Always encourage learning and provide next steps

            Provide a helpful, personalized response:"""
        )
        
        logger.info("RAG service initialized")
    
    def answer_with_context(self, user_id: str, question: str, current_lesson_id: Optional[str] = None) -> str:
        """
        Answer question using:
        1. Current lesson context
        2. Relevant past lessons
        3. Previous conversations
        """
        try:
            # Get current lesson context if available
            current_lesson_context = ""
            if current_lesson_id:
                lesson_data = self.vector_store.retrieve_lesson_content(current_lesson_id)
                current_lesson_context = lesson_data.get("content", "")[:1000]  # Limit context length
            
            # Retrieve relevant context from vector DB
            context_docs = self.vector_store.retrieve_relevant_context(
                user_id, question, k=5
            )
            
            # Format context for the prompt
            context_text = ""
            for i, doc in enumerate(context_docs):
                doc_type = doc.metadata.get("type", "unknown")
                timestamp = doc.metadata.get("timestamp", "")
                context_text += f"\n[{i+1}] {doc_type.upper()} ({timestamp}):\n{doc.page_content}\n"
            
            # Generate response using LLM with context
            prompt = self.response_template.format(
                context=context_text,
                question=question,
                current_lesson=current_lesson_context
            )
            
            response = self.llm.invoke(prompt)
            
            logger.info(f"Generated context-aware response for user {user_id}")
            return response
            
        except Exception as e:
            logger.error(f"Failed to generate context-aware response: {e}")
            # Fallback to simple response
            return f"I apologize, but I encountered an issue retrieving your learning history. Let me answer your question directly: {question}"
    
    def recreate_session_from_vectors(self, user_id: str, lesson_id: str) -> Dict[str, Any]:
        """Reconstruct lesson view from vectors"""
        try:
            # Retrieve lesson content
            lesson_data = self.vector_store.retrieve_lesson_content(lesson_id)
            
            # Retrieve user's conversation for this lesson
            user_store = self.vector_store._get_user_store(user_id)
            conversation_docs = user_store.similarity_search(
                f"lesson_id:{lesson_id}",
                k=20,
                filter={"lesson_id": lesson_id, "type": "conversation"}
            )
            
            # Retrieve user's code submissions
            code_docs = user_store.similarity_search(
                f"lesson_id:{lesson_id}",
                k=20,
                filter={"lesson_id": lesson_id, "type": "code_submission"}
            )
            
            # Format conversations
            conversations = []
            for doc in conversation_docs:
                conversations.append({
                    "content": doc.page_content,
                    "timestamp": doc.metadata.get("timestamp"),
                    "chunk_id": doc.metadata.get("chunk_id")
                })
            
            # Format code submissions
            code_submissions = []
            for doc in code_docs:
                code_submissions.append({
                    "content": doc.page_content,
                    "score": doc.metadata.get("score"),
                    "timestamp": doc.metadata.get("timestamp"),
                    "chunk_id": doc.metadata.get("chunk_id")
                })
            
            return {
                'lesson': lesson_data,
                'conversations': conversations,
                'code_submissions': code_submissions
            }
            
        except Exception as e:
            logger.error(f"Failed to recreate session from vectors: {e}")
            return {
                'lesson': {"content": "", "examples": [], "exercises": []},
                'conversations': [],
                'code_submissions': []
            }
    
    def get_learning_progress_summary(self, user_id: str) -> Dict[str, Any]:
        """Get a summary of user's learning progress"""
        try:
            # Get lesson history
            lesson_history = self.vector_store.get_lesson_history(user_id)
            
            # Analyze progress
            total_lessons = len(lesson_history)
            completed_lessons = len([l for l in lesson_history if l.get("type") == "conversation"])
            
            # Get recent topics
            recent_topics = []
            for lesson in lesson_history[:5]:  # Last 5 lessons
                recent_topics.append({
                    "lesson_id": lesson["lesson_id"],
                    "preview": lesson["preview"],
                    "timestamp": lesson["timestamp"]
                })
            
            # Calculate learning patterns
            code_scores = [l.get("score", 0) for l in lesson_history if l.get("score") is not None]
            avg_score = sum(code_scores) / len(code_scores) if code_scores else 0
            
            return {
                "total_lessons": total_lessons,
                "completed_lessons": completed_lessons,
                "completion_rate": (completed_lessons / total_lessons * 100) if total_lessons > 0 else 0,
                "average_score": avg_score,
                "recent_topics": recent_topics,
                "learning_streak": self._calculate_learning_streak(lesson_history)
            }
            
        except Exception as e:
            logger.error(f"Failed to get learning progress summary: {e}")
            return {
                "total_lessons": 0,
                "completed_lessons": 0,
                "completion_rate": 0,
                "average_score": 0,
                "recent_topics": [],
                "learning_streak": 0
            }
    
    def _calculate_learning_streak(self, lesson_history: List[Dict[str, Any]]) -> int:
        """Calculate consecutive days of learning"""
        try:
            from datetime import datetime, timedelta
            
            # Group by date
            dates = set()
            for lesson in lesson_history:
                timestamp = lesson.get("timestamp")
                if timestamp:
                    try:
                        date = datetime.fromisoformat(timestamp).date()
                        dates.add(date)
                    except (ValueError, AttributeError, TypeError):
                        continue
            
            # Calculate streak
            if not dates:
                return 0
            
            sorted_dates = sorted(dates, reverse=True)
            streak = 0
            current_date = datetime.now().date()
            
            for date in sorted_dates:
                if date == current_date or date == current_date - timedelta(days=streak):
                    streak += 1
                    current_date = date
                else:
                    break
            
            return streak
            
        except Exception as e:
            logger.error(f"Failed to calculate learning streak: {e}")
            return 0
    
    def suggest_next_topics(self, user_id: str, current_skill_level: str) -> List[Dict[str, Any]]:
        """Suggest next learning topics based on progress"""
        try:
            # Get user's learning history
            lesson_history = self.vector_store.get_lesson_history(user_id)
            
            # Get topics they've covered
            covered_topics = set()
            for lesson in lesson_history:
                lesson_id = lesson.get("lesson_id", "")
                if lesson_id:
                    # Extract topic from lesson_id (simplified)
                    topic = lesson_id.split("_")[-1] if "_" in lesson_id else lesson_id
                    covered_topics.add(topic)
            
            # Define curriculum progression
            curriculum = {
                "beginner": [
                    {"topic": "variables", "title": "Variables and Data Types", "prerequisites": []},
                    {"topic": "operators", "title": "Operators and Expressions", "prerequisites": ["variables"]},
                    {"topic": "conditionals", "title": "If/Else Statements", "prerequisites": ["operators"]},
                    {"topic": "loops", "title": "For and While Loops", "prerequisites": ["conditionals"]},
                    {"topic": "lists", "title": "Lists and Indexing", "prerequisites": ["loops"]},
                    {"topic": "dictionaries", "title": "Dictionaries", "prerequisites": ["lists"]},
                    {"topic": "functions", "title": "Functions", "prerequisites": ["dictionaries"]},
                ],
                "intermediate": [
                    {"topic": "numpy", "title": "NumPy Arrays", "prerequisites": ["functions"]},
                    {"topic": "pandas", "title": "Pandas DataFrames", "prerequisites": ["numpy"]},
                    {"topic": "matplotlib", "title": "Data Visualization", "prerequisites": ["pandas"]},
                    {"topic": "file_io", "title": "File I/O", "prerequisites": ["matplotlib"]},
                ],
                "advanced": [
                    {"topic": "machine_learning", "title": "Machine Learning Basics", "prerequisites": ["file_io"]},
                    {"topic": "data_analysis", "title": "Advanced Data Analysis", "prerequisites": ["machine_learning"]},
                ]
            }
            
            # Find next topics
            level_curriculum = curriculum.get(current_skill_level.lower(), [])
            suggested_topics = []
            
            for topic_info in level_curriculum:
                topic = topic_info["topic"]
                prerequisites = topic_info["prerequisites"]
                
                # Check if prerequisites are met
                prerequisites_met = all(prereq in covered_topics for prereq in prerequisites)
                
                if prerequisites_met and topic not in covered_topics:
                    suggested_topics.append({
                        "topic": topic,
                        "title": topic_info["title"],
                        "reason": f"Prerequisites met: {', '.join(prerequisites)}" if prerequisites else "Starting point"
                    })
            
            return suggested_topics[:3]  # Return top 3 suggestions
            
        except Exception as e:
            logger.error(f"Failed to suggest next topics: {e}")
            return []


# Global instance - will be initialized after vector_store_manager
rag_service = None

def get_rag_service():
    """Get or create RAG service instance"""
    global rag_service
    if rag_service is None:
        from src.services.vector_store import vector_store_manager
        rag_service = RAGService(vector_store_manager)
    return rag_service
