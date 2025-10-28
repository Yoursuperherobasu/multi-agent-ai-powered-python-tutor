"""
Data models for the Python Tutor AI Agent.
Uses Pydantic for validation and dataclasses for type hints.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional, Any
from enum import Enum
from pydantic import BaseModel, Field, validator


class SkillLevel(str, Enum):
    """Learner skill level enumeration."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class TopicStatus(str, Enum):
    """Topic completion status."""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    NEEDS_REVIEW = "needs_review"


class SessionPhase(str, Enum):
    """Current phase in the teaching cycle."""
    INITIALIZATION = "initialization"
    TEACHING = "teaching"
    PRACTICE = "practice"
    EVALUATION = "evaluation"
    CHAT = "chat"
    SUMMARY = "summary"


# ============= Pydantic Models (for API/validation) =============

class LearnerCreate(BaseModel):
    """Model for creating a new learner."""
    name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    skill_level: SkillLevel
    learning_goal: str = Field(default="General Python Programming")


class TopicInfo(BaseModel):
    """Information about a learning topic."""
    topic_id: str
    topic_name: str
    category: str
    difficulty_level: int = Field(ge=1, le=10)
    prerequisites: List[str] = Field(default_factory=list)
    description: str
    estimated_duration_minutes: int


class ProgressUpdate(BaseModel):
    """Model for updating learner progress."""
    learner_id: str
    topic_id: str
    mastery_score: int = Field(ge=0, le=100)
    status: TopicStatus


class CodeSubmissionRequest(BaseModel):
    """Request model for code submission."""
    code: str
    topic_id: str
    exercise_prompt: str


class ExecutionResultModel(BaseModel):
    """Result of code execution."""
    success: bool
    output: str = ""
    errors: str = ""
    execution_time: float = 0.0
    memory_used: int = 0


# ============= Dataclass Models (for internal use) =============

@dataclass
class Learner:
    """Represents a learner/student."""
    learner_id: str
    name: str
    email: str
    skill_level: SkillLevel
    learning_goal: str
    created_at: datetime
    last_active: datetime
    total_sessions: int = 0
    total_topics_completed: int = 0
    current_streak_days: int = 0


@dataclass
class Topic:
    """Represents a learning topic."""
    topic_id: str
    topic_name: str
    category: str
    difficulty_level: int  # 1-10
    prerequisites: List[str]
    description: str
    estimated_duration_minutes: int
    example_code: Optional[str] = None
    learning_objectives: List[str] = field(default_factory=list)


@dataclass
class Progress:
    """Tracks learner progress on a topic."""
    progress_id: int
    learner_id: str
    topic_id: str
    session_id: str
    mastery_score: int  # 0-100
    attempts: int
    first_attempt_date: datetime
    last_attempt_date: datetime
    time_spent_minutes: int
    status: TopicStatus
    feedback_summary: Optional[str] = None


@dataclass
class CodeSubmission:
    """Represents a code submission by learner."""
    submission_id: int
    learner_id: str
    topic_id: str
    session_id: str
    exercise_prompt: str
    submitted_code: str
    execution_result: Dict[str, Any]
    ai_feedback: str
    score: int  # 0-100
    submitted_at: datetime
    is_correct: bool = False


@dataclass
class Session:
    """Represents a learning session."""
    session_id: str
    learner_id: str
    start_time: datetime
    current_topic: Optional[str] = None
    current_phase: SessionPhase = SessionPhase.INITIALIZATION
    conversation_history: List[Dict[str, str]] = field(default_factory=list)
    session_state: Dict[str, Any] = field(default_factory=dict)
    end_time: Optional[datetime] = None
    duration_minutes: int = 0
    topics_covered: List[str] = field(default_factory=list)
    
    def add_message(self, role: str, content: str):
        """Add a message to conversation history."""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
    
    def get_context(self, last_n: int = 10) -> List[Dict[str, str]]:
        """Get last N messages from conversation history."""
        return self.conversation_history[-last_n:]


@dataclass
class ExecutionResult:
    """Result of code execution in sandbox."""
    success: bool
    output: str
    errors: str
    execution_time: float
    memory_used: int
    exit_code: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "success": self.success,
            "output": self.output,
            "errors": self.errors,
            "execution_time": self.execution_time,
            "memory_used": self.memory_used,
            "exit_code": self.exit_code
        }


@dataclass
class LessonContent:
    """Represents generated lesson content."""
    topic_id: str
    topic_name: str
    skill_level: SkillLevel
    content: str  # Markdown formatted content
    examples: List[str]
    key_points: List[str]
    exercise_prompt: str
    expected_output: Optional[str] = None
    hints: List[str] = field(default_factory=list)
    generated_at: datetime = field(default_factory=datetime.now)


@dataclass
class EvaluationResult:
    """Result of code evaluation by evaluator agent."""
    score: int  # 0-100
    feedback: str
    execution_result: ExecutionResult
    strengths: List[str] = field(default_factory=list)
    improvements: List[str] = field(default_factory=list)
    next_steps: str = ""
    is_passing: bool = False
    
    def __post_init__(self):
        self.is_passing = self.score >= 70


@dataclass
class SessionState:
    """Detailed state of a learning session."""
    current_phase: SessionPhase
    current_topic_id: Optional[str] = None
    lesson_content: Optional[str] = None
    exercise_prompt: Optional[str] = None
    attempts_remaining: int = 3
    weak_areas: List[str] = field(default_factory=list)
    next_planned_topics: List[str] = field(default_factory=list)
    adaptive_difficulty: int = 5  # 1-10 scale
    last_interaction: datetime = field(default_factory=datetime.now)
    pending_feedback: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return {
            "current_phase": self.current_phase.value,
            "current_topic_id": self.current_topic_id,
            "lesson_content": self.lesson_content,
            "exercise_prompt": self.exercise_prompt,
            "attempts_remaining": self.attempts_remaining,
            "weak_areas": self.weak_areas,
            "next_planned_topics": self.next_planned_topics,
            "adaptive_difficulty": self.adaptive_difficulty,
            "last_interaction": self.last_interaction.isoformat(),
            "pending_feedback": self.pending_feedback
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SessionState':
        """Create from dictionary."""
        return cls(
            current_phase=SessionPhase(data.get("current_phase", "initialization")),
            current_topic_id=data.get("current_topic_id"),
            lesson_content=data.get("lesson_content"),
            exercise_prompt=data.get("exercise_prompt"),
            attempts_remaining=data.get("attempts_remaining", 3),
            weak_areas=data.get("weak_areas", []),
            next_planned_topics=data.get("next_planned_topics", []),
            adaptive_difficulty=data.get("adaptive_difficulty", 5),
            last_interaction=datetime.fromisoformat(
                data.get("last_interaction", datetime.now().isoformat())
            ),
            pending_feedback=data.get("pending_feedback")
        )


# ============= Response Models =============

class APIResponse(BaseModel):
    """Standard API response wrapper."""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    message: Optional[str] = None


class LessonResponse(BaseModel):
    """Response for lesson generation."""
    lesson_content: str
    exercise_prompt: str
    topic_name: str
    estimated_time: int


class EvaluationResponse(BaseModel):
    """Response for code evaluation."""
    score: int
    feedback: str
    is_correct: bool
    next_action: str  # "continue", "retry", "review"


# Export all models
__all__ = [
    'SkillLevel', 'TopicStatus', 'SessionPhase',
    'LearnerCreate', 'TopicInfo', 'ProgressUpdate',
    'CodeSubmissionRequest', 'ExecutionResultModel',
    'Learner', 'Topic', 'Progress', 'CodeSubmission',
    'Session', 'ExecutionResult', 'LessonContent',
    'EvaluationResult', 'SessionState',
    'APIResponse', 'LessonResponse', 'EvaluationResponse'
]

