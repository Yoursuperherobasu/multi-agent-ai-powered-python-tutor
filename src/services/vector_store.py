"""
Vector Store Manager for FAISS-based storage of lessons, conversations, and code.
Uses sentence-transformers for embeddings and FAISS for efficient similarity search.
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from functools import lru_cache

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from src.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class VectorStoreManager:
    """Manages FAISS vector store for lessons, conversations, and code"""
    
    def __init__(self):
        """Initialize vector store with embeddings model"""
        try:
            # Use sentence-transformers for embeddings (no API needed)
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
            self.vector_store_path = settings.data_dir / "vector_store"
            self.vector_store_path.mkdir(exist_ok=True)
            
            # Text splitter for chunking large content
            self.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                length_function=len,
            )
            
            # Store for each user's namespace
            self.user_stores: Dict[str, FAISS] = {}
            self.global_store: Optional[FAISS] = None
            
            logger.info("Vector store manager initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
            raise
    
    def _get_user_store(self, user_id: str) -> FAISS:
        """Get or create FAISS store for a specific user"""
        if user_id not in self.user_stores:
            store_path = self.vector_store_path / f"user_{user_id}"
            if store_path.exists():
                try:
                    self.user_stores[user_id] = FAISS.load_local(
                        str(store_path), 
                        self.embeddings,
                        allow_dangerous_deserialization=True
                    )
                    logger.info(f"Loaded existing vector store for user {user_id}")
                except Exception as e:
                    logger.warning(f"Failed to load existing store for user {user_id}: {e}")
                    self.user_stores[user_id] = FAISS.from_texts(
                        ["Welcome to your learning journey!"], 
                        self.embeddings
                    )
            else:
                self.user_stores[user_id] = FAISS.from_texts(
                    ["Welcome to your learning journey!"], 
                    self.embeddings
                )
                logger.info(f"Created new vector store for user {user_id}")
        
        return self.user_stores[user_id]
    
    def _get_global_store(self) -> FAISS:
        """Get or create global FAISS store for lessons"""
        if self.global_store is None:
            store_path = self.vector_store_path / "global_lessons"
            if store_path.exists():
                try:
                    self.global_store = FAISS.load_local(
                        str(store_path), 
                        self.embeddings,
                        allow_dangerous_deserialization=True
                    )
                    logger.info("Loaded existing global lesson store")
                except Exception as e:
                    logger.warning(f"Failed to load global store: {e}")
                    self.global_store = FAISS.from_texts(
                        ["Python programming fundamentals"], 
                        self.embeddings
                    )
            else:
                self.global_store = FAISS.from_texts(
                    ["Python programming fundamentals"], 
                    self.embeddings
                )
                logger.info("Created new global lesson store")
        
        return self.global_store
    
    def store_lesson_content(self, lesson_id: str, content: str, examples: List[str], exercises: List[str]) -> str:
        """Store lesson as embeddings in global store"""
        try:
            # Combine all lesson content
            full_content = f"""
            Lesson Content:
            {content}
            
            Examples:
            {chr(10).join(examples)}
            
            Exercises:
            {chr(10).join(exercises)}
            """
            
            # Split into chunks
            chunks = self.text_splitter.split_text(full_content)
            
            # Create documents with metadata
            documents = []
            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "lesson_id": lesson_id,
                        "chunk_id": i,
                        "type": "lesson_content",
                        "timestamp": datetime.now().isoformat()
                    }
                )
                documents.append(doc)
            
            # Add to global store
            global_store = self._get_global_store()
            global_store.add_documents(documents)
            
            # Save to disk
            store_path = self.vector_store_path / "global_lessons"
            global_store.save_local(str(store_path))
            
            logger.info(f"Stored lesson {lesson_id} with {len(documents)} chunks")
            return f"lesson_{lesson_id}"
            
        except Exception as e:
            logger.error(f"Failed to store lesson content: {e}")
            raise
    
    def store_conversation(self, user_id: str, lesson_id: str, conversation_history: List[Tuple[str, str]]) -> str:
        """Store conversation as embeddings in user's namespace"""
        try:
            # Convert conversation to text
            conversation_text = ""
            for question, answer in conversation_history:
                conversation_text += f"Q: {question}\nA: {answer}\n\n"
            
            # Split into chunks
            chunks = self.text_splitter.split_text(conversation_text)
            
            # Create documents with metadata
            documents = []
            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "user_id": user_id,
                        "lesson_id": lesson_id,
                        "chunk_id": i,
                        "type": "conversation",
                        "timestamp": datetime.now().isoformat()
                    }
                )
                documents.append(doc)
            
            # Add to user's store
            user_store = self._get_user_store(user_id)
            user_store.add_documents(documents)
            
            # Save to disk
            store_path = self.vector_store_path / f"user_{user_id}"
            user_store.save_local(str(store_path))
            
            logger.info(f"Stored conversation for user {user_id}, lesson {lesson_id}")
            return f"conversation_{user_id}_{lesson_id}"
            
        except Exception as e:
            logger.error(f"Failed to store conversation: {e}")
            raise
    
    def store_code_submission(self, user_id: str, lesson_id: str, code: str, feedback: str, score: float) -> str:
        """Store code and feedback as embeddings"""
        try:
            # Create document with code + feedback
            content = f"""
            Code Submission:
            ```python
            {code}
            ```
            
            Feedback:
            {feedback}
            
            Score: {score}
            """
            
            # Split into chunks
            chunks = self.text_splitter.split_text(content)
            
            # Create documents with metadata
            documents = []
            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "user_id": user_id,
                        "lesson_id": lesson_id,
                        "chunk_id": i,
                        "type": "code_submission",
                        "score": score,
                        "timestamp": datetime.now().isoformat()
                    }
                )
                documents.append(doc)
            
            # Add to user's store
            user_store = self._get_user_store(user_id)
            user_store.add_documents(documents)
            
            # Save to disk
            store_path = self.vector_store_path / f"user_{user_id}"
            user_store.save_local(str(store_path))
            
            logger.info(f"Stored code submission for user {user_id}, lesson {lesson_id}")
            return f"code_{user_id}_{lesson_id}"
            
        except Exception as e:
            logger.error(f"Failed to store code submission: {e}")
            raise
    
    def retrieve_lesson_content(self, lesson_id: str) -> Dict[str, Any]:
        """Retrieve full lesson from vectors"""
        try:
            global_store = self._get_global_store()
            
            # Search for lesson content
            docs = global_store.similarity_search(
                f"lesson_id:{lesson_id}",
                k=10,
                filter={"lesson_id": lesson_id}
            )
            
            if not docs:
                logger.warning(f"No lesson content found for {lesson_id}")
                return {"content": "", "examples": [], "exercises": []}
            
            # Reconstruct lesson content
            content_parts = []
            examples = []
            exercises = []
            
            for doc in sorted(docs, key=lambda x: x.metadata.get("chunk_id", 0)):
                content_parts.append(doc.page_content)
            
            full_content = "\n".join(content_parts)
            
            # Extract examples and exercises (simplified parsing)
            if "Examples:" in full_content:
                examples_section = full_content.split("Examples:")[1].split("Exercises:")[0]
                examples = [ex.strip() for ex in examples_section.split("\n") if ex.strip()]
            
            if "Exercises:" in full_content:
                exercises_section = full_content.split("Exercises:")[1]
                exercises = [ex.strip() for ex in exercises_section.split("\n") if ex.strip()]
            
            return {
                "content": full_content,
                "examples": examples,
                "exercises": exercises
            }
            
        except Exception as e:
            logger.error(f"Failed to retrieve lesson content: {e}")
            return {"content": "", "examples": [], "exercises": []}
    
    @lru_cache(maxsize=64)
    def _cached_retrieve_relevant_context(self, user_id: str, query: str, k: int = 5) -> List[Document]:
        """Cached version of retrieve_relevant_context for performance."""
        try:
            user_store = self._get_user_store(user_id)
            
            # Search user's namespace
            docs = user_store.similarity_search(query, k=k)
            
            logger.info(f"Retrieved {len(docs)} relevant contexts for query: {query[:50]}...")
            return docs
            
        except Exception as e:
            logger.error(f"Failed to retrieve relevant context: {e}")
            return []
    
    def retrieve_relevant_context(self, user_id: str, query: str, k: int = 5) -> List[Document]:
        """RAG: Find relevant past lessons/conversations for current query"""
        return self._cached_retrieve_relevant_context(user_id, query, k)
    
    def get_lesson_history(self, user_id: str, chapter_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all lessons user has completed"""
        try:
            user_store = self._get_user_store(user_id)
            
            # Search for conversation and code submission metadata
            docs = user_store.similarity_search("lesson", k=50)
            
            lesson_summaries = []
            seen_lessons = set()
            
            for doc in docs:
                metadata = doc.metadata
                lesson_id = metadata.get("lesson_id")
                
                if lesson_id and lesson_id not in seen_lessons:
                    seen_lessons.add(lesson_id)
                    
                    # Filter by chapter if specified
                    if chapter_id and not lesson_id.startswith(chapter_id):
                        continue
                    
                    lesson_summaries.append({
                        "lesson_id": lesson_id,
                        "type": metadata.get("type", "unknown"),
                        "timestamp": metadata.get("timestamp"),
                        "score": metadata.get("score"),
                        "preview": doc.page_content[:200] + "..."
                    })
            
            # Sort by timestamp
            lesson_summaries.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
            
            logger.info(f"Retrieved {len(lesson_summaries)} lesson summaries for user {user_id}")
            return lesson_summaries
            
        except Exception as e:
            logger.error(f"Failed to get lesson history: {e}")
            return []
    
    def search_lessons(self, query: str, k: int = 10) -> List[Document]:
        """Search across all lessons globally"""
        try:
            global_store = self._get_global_store()
            docs = global_store.similarity_search(query, k=k)
            
            logger.info(f"Found {len(docs)} lessons matching: {query[:50]}...")
            return docs
            
        except Exception as e:
            logger.error(f"Failed to search lessons: {e}")
            return []
    
    def save_all_stores(self):
        """Save all vector stores to disk"""
        try:
            # Save user stores
            for user_id, store in self.user_stores.items():
                store_path = self.vector_store_path / f"user_{user_id}"
                store.save_local(str(store_path))
            
            # Save global store
            if self.global_store:
                store_path = self.vector_store_path / "global_lessons"
                self.global_store.save_local(str(store_path))
            
            logger.info("All vector stores saved to disk")
            
        except Exception as e:
            logger.error(f"Failed to save vector stores: {e}")
            raise


# Global instance
vector_store_manager = VectorStoreManager()
