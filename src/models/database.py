"""
SQLAlchemy database models for Python Tutor AI Agent.
Defines database schema and ORM mappings.
"""

from datetime import datetime
from typing import List
from sqlalchemy import (
    create_engine, Column, Integer, String, Text,
    DateTime, ForeignKey, CheckConstraint, Boolean, Float
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker, Session

from src.config import settings

# Create base class for models
Base = declarative_base()


class LearnerDB(Base):
    """Learner/Student table."""
    __tablename__ = 'learners'
    
    learner_id = Column(String(50), primary_key=True)  # Keep as UUID for vector DB key
    email = Column(String(100), unique=True, nullable=False)  # Unique identifier for login
    name = Column(String(100), nullable=False)
    skill_level = Column(String(20), nullable=False)
    learning_goal = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    total_sessions = Column(Integer, default=0)
    total_topics_completed = Column(Integer, default=0)
    current_streak_days = Column(Integer, default=0)
    last_lesson_id = Column(String(50), nullable=True)
    total_lessons_completed = Column(Integer, default=0)
    current_chapter_id = Column(String(50), nullable=True)
    current_learning_day = Column(Integer, default=1)  # Current day in 30-day curriculum
    vector_db_namespace = Column(String(100))  # Namespace in FAISS for this user
    
    # Progress tracking columns
    lesson_completion_status = Column(Text, default='{}')  # JSON: {day: {completed: bool, score: float, date: str}}
    quiz_scores = Column(Text, default='{}')  # JSON: {day: [{question_id, score, date}]}
    code_grades = Column(Text, default='{}')  # JSON: {day: [{submission_id, grade, score, date}]}
    is_review_mode = Column(Boolean, default=False)  # Flag for review mode
    
    # Relationships
    sessions = relationship("SessionDB", back_populates="learner", cascade="all, delete-orphan")
    progress = relationship("ProgressDB", back_populates="learner", cascade="all, delete-orphan")
    submissions = relationship("CodeSubmissionDB", back_populates="learner", cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint(skill_level.in_(['beginner', 'intermediate', 'advanced'])),
    )


class TopicDB(Base):
    """Learning topics table."""
    __tablename__ = 'topics'
    
    topic_id = Column(String(50), primary_key=True)
    topic_name = Column(String(100), unique=True, nullable=False)
    category = Column(String(50))
    difficulty_level = Column(Integer, nullable=False)
    prerequisites = Column(Text)  # JSON array
    description = Column(Text)
    estimated_duration_minutes = Column(Integer)
    example_code = Column(Text)
    learning_objectives = Column(Text)  # JSON array
    
    # Relationships
    progress = relationship("ProgressDB", back_populates="topic")
    submissions = relationship("CodeSubmissionDB", back_populates="topic")
    
    __table_args__ = (
        CheckConstraint('difficulty_level >= 1 AND difficulty_level <= 10'),
    )


class ChapterDB(Base):
    """Learning chapters table."""
    __tablename__ = 'chapters'
    
    chapter_id = Column(String(50), primary_key=True)
    chapter_number = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    skill_level = Column(String(20), nullable=False)
    category = Column(String(50))  # "Python Basics", "Data Science", etc.
    prerequisites = Column(Text)  # JSON list
    total_lessons = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    lessons = relationship("LessonDB", back_populates="chapter", cascade="all, delete-orphan")
    progress = relationship("ProgressDB", back_populates="chapter")
    
    __table_args__ = (
        CheckConstraint(skill_level.in_(['beginner', 'intermediate', 'advanced'])),
    )


class LessonDB(Base):
    """Learning lessons table (metadata only)."""
    __tablename__ = 'lessons'
    
    lesson_id = Column(String(50), primary_key=True)
    chapter_id = Column(String(50), ForeignKey('chapters.chapter_id'))
    lesson_number = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    topic_keywords = Column(Text)  # JSON list for search
    duration_minutes = Column(Integer)
    vector_db_key = Column(String(100))  # Key to retrieve full content from FAISS
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    chapter = relationship("ChapterDB", back_populates="lessons")
    progress = relationship("ProgressDB", back_populates="lesson")


class SessionDB(Base):
    """Learning sessions table."""
    __tablename__ = 'sessions'
    
    session_id = Column(String(50), primary_key=True)
    learner_id = Column(String(50), ForeignKey('learners.learner_id'), nullable=False)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    duration_minutes = Column(Integer, default=0)
    topics_covered = Column(Text)  # JSON array
    session_state = Column(Text)  # JSON serialized state
    current_topic_id = Column(String(50), nullable=True)
    current_phase = Column(String(20), default='initialization')
    
    # Relationships
    learner = relationship("LearnerDB", back_populates="sessions")
    progress = relationship("ProgressDB", back_populates="session")
    submissions = relationship("CodeSubmissionDB", back_populates="session")
    conversations = relationship("ConversationDB", back_populates="session", cascade="all, delete-orphan")


class ProgressDB(Base):
    """Progress tracking table."""
    __tablename__ = 'progress'
    
    progress_id = Column(Integer, primary_key=True, autoincrement=True)
    learner_id = Column(String(50), ForeignKey('learners.learner_id'), nullable=False)
    topic_id = Column(String(50), ForeignKey('topics.topic_id'), nullable=True)  # Keep for backward compatibility
    session_id = Column(String(50), ForeignKey('sessions.session_id'), nullable=False)
    chapter_id = Column(String(50), ForeignKey('chapters.chapter_id'), nullable=True)
    lesson_id = Column(String(50), ForeignKey('lessons.lesson_id'), nullable=True)
    mastery_score = Column(Integer, default=0)
    attempts = Column(Integer, default=1)
    first_attempt_date = Column(DateTime, default=datetime.utcnow)
    last_attempt_date = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    time_spent_minutes = Column(Integer, default=0)
    status = Column(String(20), default='in_progress')
    feedback_summary = Column(Text, nullable=True)
    completion_percentage = Column(Integer, default=0)
    last_accessed = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    learner = relationship("LearnerDB", back_populates="progress")
    topic = relationship("TopicDB", back_populates="progress")
    session = relationship("SessionDB", back_populates="progress")
    chapter = relationship("ChapterDB", back_populates="progress")
    lesson = relationship("LessonDB", back_populates="progress")
    
    __table_args__ = (
        CheckConstraint('mastery_score >= 0 AND mastery_score <= 100'),
        CheckConstraint('completion_percentage >= 0 AND completion_percentage <= 100'),
        CheckConstraint(status.in_(['not_started', 'in_progress', 'completed', 'needs_review'])),
    )


class CodeSubmissionDB(Base):
    """Code submissions table."""
    __tablename__ = 'code_submissions'
    
    submission_id = Column(Integer, primary_key=True, autoincrement=True)
    learner_id = Column(String(50), ForeignKey('learners.learner_id'), nullable=False)
    topic_id = Column(String(50), ForeignKey('topics.topic_id'), nullable=True)  # Keep for backward compatibility
    session_id = Column(String(50), ForeignKey('sessions.session_id'), nullable=False)
    lesson_id = Column(String(50), ForeignKey('lessons.lesson_id'), nullable=True)
    exercise_prompt = Column(Text, nullable=True)  # Store in vector DB instead
    submitted_code = Column(Text, nullable=True)  # Store in vector DB instead
    execution_result = Column(Text)  # JSON with output, errors, etc.
    ai_feedback = Column(Text)  # Store in vector DB instead
    score = Column(Integer, default=0)
    is_correct = Column(Boolean, default=False)
    execution_time = Column(Float, default=0.0)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    vector_db_key = Column(String(100))  # Key to retrieve full content from FAISS
    
    # Relationships
    learner = relationship("LearnerDB", back_populates="submissions")
    topic = relationship("TopicDB", back_populates="submissions")
    session = relationship("SessionDB", back_populates="submissions")
    lesson = relationship("LessonDB")
    
    __table_args__ = (
        CheckConstraint('score >= 0 AND score <= 100'),
    )


class ConversationDB(Base):
    """Conversation history table."""
    __tablename__ = 'conversations'
    
    conversation_id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(50), ForeignKey('sessions.session_id'), nullable=False)
    learner_id = Column(String(50), ForeignKey('learners.learner_id'), nullable=False)
    role = Column(String(20), nullable=False)  # 'user' or 'assistant'
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("SessionDB", back_populates="conversations")
    
    __table_args__ = (
        CheckConstraint(role.in_(['user', 'assistant'])),
    )


# Database Engine and Session Factory
def create_db_engine():
    """Create database engine."""
    db_path = settings.get_database_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    engine = create_engine(
        f'sqlite:///{db_path}',
        echo=settings.debug_mode,
        connect_args={"check_same_thread": False}  # For SQLite
    )
    return engine


def init_database(engine=None):
    """Initialize database tables."""
    if engine is None:
        engine = create_db_engine()
    
    Base.metadata.create_all(engine)
    return engine


def get_session_factory(engine=None):
    """Get SQLAlchemy session factory."""
    if engine is None:
        engine = create_db_engine()
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal


def get_db_session() -> Session:
    """Get a database session."""
    SessionLocal = get_session_factory()
    return SessionLocal()


# Export all
__all__ = [
    'Base',
    'LearnerDB', 'TopicDB', 'ChapterDB', 'LessonDB', 'SessionDB',
    'ProgressDB', 'CodeSubmissionDB', 'ConversationDB',
    'create_db_engine', 'init_database',
    'get_session_factory', 'get_db_session'
]

