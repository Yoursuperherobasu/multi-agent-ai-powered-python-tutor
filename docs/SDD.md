# 🏗️ SYSTEM DESIGN DOCUMENT (SDD)

## 📘 Project Title

**AI-Powered Python Mentor - System Design Specification**

*Version 1.0 | Date: October 26, 2025*

---

## 📑 Table of Contents

1. [Introduction](#1-introduction)
2. [System Architecture](#2-system-architecture)
3. [Component Design](#3-component-design)
4. [Data Models & Schema](#4-data-models--schema)
5. [Agent Architecture (CrewAI)](#5-agent-architecture-crewai)
6. [API Integrations](#6-api-integrations)
7. [Workflow & Sequence Diagrams](#7-workflow--sequence-diagrams)
8. [Security Design](#8-security-design)
9. [Performance Considerations](#9-performance-considerations)
10. [Deployment Architecture](#10-deployment-architecture)
11. [Technology Stack Details](#11-technology-stack-details)
12. [Error Handling & Logging](#12-error-handling--logging)

---

## 1. Introduction

### 1.1 Purpose

This document provides detailed system design specifications for the AI-Powered Python Mentor, defining architecture, component interactions, data flows, and technical implementation guidelines.

### 1.2 Scope

Covers Phase 1 (MVP) through Phase 4 (Persistence) implementation details, with extensibility considerations for Phase 5.

### 1.3 Definitions

- **LLM**: Large Language Model (Google Gemini Flash)
- **Agent**: Autonomous AI entity with specific role in CrewAI framework
- **Session**: Single continuous learning interaction
- **Topic**: Atomic learning unit (e.g., "for loops", "list comprehension")
- **Mastery Score**: 0-100 scale indicating learner's grasp of a topic

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Gradio Web Interface                     │  │
│  │  • Chat Window  • Code Editor  • Progress Dashboard  │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/WebSocket
┌────────────────────────┴────────────────────────────────────┐
│                   APPLICATION LAYER                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │          Session Manager & Orchestrator              │  │
│  │  • State Management  • Request Routing  • Memory     │  │
│  └─────────────┬────────────────────────────────────────┘  │
│                │                                             │
│  ┌─────────────┴────────────────────────────────────────┐  │
│  │              CrewAI Agent Framework                   │  │
│  │  ┌──────────┐  ┌──────────┐  ┌────────────────────┐ │  │
│  │  │ Teacher  │  │Evaluator │  │ Memory Manager     │ │  │
│  │  │  Agent   │  │  Agent   │  │     Agent          │ │  │
│  │  └──────────┘  └──────────┘  └────────────────────┘ │  │
│  │  ┌──────────┐  ┌──────────┐                         │  │
│  │  │Curriculum│  │ Question │                         │  │
│  │  │ Designer │  │  Handler │                         │  │
│  │  └──────────┘  └──────────┘                         │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                     AI LAYER                                 │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Google Gemini Flash 2.0 API                  │  │
│  │  • Lesson Generation  • Code Review  • Q&A           │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                   DATA LAYER                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────────┐   │
│  │   SQLite    │  │    JSON     │  │   FAISS Vector   │   │
│  │  Database   │  │   Session   │  │   Store (Opt.)   │   │
│  │             │  │    Cache    │  │                  │   │
│  └─────────────┘  └─────────────┘  └──────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│               CODE EXECUTION SANDBOX                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │     Isolated Python Subprocess Environment           │  │
│  │  • Resource Limits  • Timeout Controls  • Safe I/O   │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Architecture Patterns

- **Multi-Agent System**: CrewAI orchestrates specialized agents
- **Event-Driven**: Asynchronous message passing between agents
- **Repository Pattern**: Data access abstraction layer
- **Strategy Pattern**: Adaptive difficulty and teaching approaches
- **State Machine**: Session state management

---

## 3. Component Design

### 3.1 Gradio UI Layer

#### 3.1.1 Interface Components

```python
# Main Interface Structure
gr.Blocks([
    gr.Row([
        gr.Column([
            gr.Chatbot(label="AI Tutor"),
            gr.Textbox(label="Your Response"),
            gr.Button("Send")
        ], scale=2),
        gr.Column([
            gr.Code(label="Code Editor", language="python"),
            gr.Button("Submit Code"),
            gr.JSON(label="Test Results", visible=False)
        ], scale=2),
        gr.Column([
            gr.ProgressBar(label="Topic Progress"),
            gr.JSON(label="Learning Stats"),
            gr.Button("View History")
        ], scale=1)
    ])
])
```

#### 3.1.2 State Management

- Session state stored in `gr.State()`
- Real-time progress updates via event handlers
- WebSocket for bi-directional communication

### 3.2 Session Manager

**Responsibilities:**
- Initialize/resume learner sessions
- Manage conversation context
- Route requests to appropriate agents
- Handle auto-save (every 2 minutes)

**Key Methods:**
```python
class SessionManager:
    def initialize_session(learner_id: str, skill_level: str) -> Session
    def resume_session(learner_id: str) -> Session
    def save_state(session: Session) -> None
    def get_context(session: Session) -> Dict
    def route_message(message: str, session: Session) -> Response
```

### 3.3 CrewAI Agent System

See [Section 5](#5-agent-architecture-crewai) for detailed agent architecture.

### 3.4 Code Execution Sandbox

**Security Features:**
- Subprocess isolation with `subprocess.run()`
- 5-second timeout limit
- Memory limit: 100MB
- No network access
- Restricted imports (no `os`, `sys`, `subprocess`)

**Implementation:**
```python
class CodeSandbox:
    TIMEOUT = 5
    ALLOWED_IMPORTS = ['math', 'random', 'datetime', 'collections', 
                       'itertools', 'json', 'numpy', 'pandas']
    
    def execute_code(code: str) -> ExecutionResult:
        # Validate imports
        # Run in subprocess with resource limits
        # Capture stdout, stderr, return value
        # Return ExecutionResult object
```

### 3.5 Database Manager

**Responsibilities:**
- CRUD operations for learner data
- Session persistence
- Progress tracking
- Query optimization

---

## 4. Data Models & Schema

### 4.1 Database Schema (SQLite)

#### 4.1.1 Learners Table

```sql
CREATE TABLE learners (
    learner_id TEXT PRIMARY KEY,
    name TEXT,
    email TEXT UNIQUE,
    skill_level TEXT CHECK(skill_level IN ('beginner', 'intermediate', 'advanced')),
    learning_goal TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_active TIMESTAMP,
    total_sessions INTEGER DEFAULT 0,
    total_topics_completed INTEGER DEFAULT 0
);
```

#### 4.1.2 Sessions Table

```sql
CREATE TABLE sessions (
    session_id TEXT PRIMARY KEY,
    learner_id TEXT REFERENCES learners(learner_id),
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    duration_minutes INTEGER,
    topics_covered TEXT, -- JSON array
    session_state TEXT, -- JSON serialized state
    FOREIGN KEY (learner_id) REFERENCES learners(learner_id)
);
```

#### 4.1.3 Topics Table

```sql
CREATE TABLE topics (
    topic_id TEXT PRIMARY KEY,
    topic_name TEXT UNIQUE NOT NULL,
    category TEXT, -- 'basics', 'intermediate', 'data_science'
    difficulty_level INTEGER CHECK(difficulty_level BETWEEN 1 AND 10),
    prerequisites TEXT, -- JSON array of topic_ids
    description TEXT,
    estimated_duration_minutes INTEGER
);
```

#### 4.1.4 Progress Table

```sql
CREATE TABLE progress (
    progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
    learner_id TEXT REFERENCES learners(learner_id),
    topic_id TEXT REFERENCES topics(topic_id),
    session_id TEXT REFERENCES sessions(session_id),
    mastery_score INTEGER CHECK(mastery_score BETWEEN 0 AND 100),
    attempts INTEGER DEFAULT 1,
    first_attempt_date TIMESTAMP,
    last_attempt_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    time_spent_minutes INTEGER,
    status TEXT CHECK(status IN ('in_progress', 'completed', 'needs_review')),
    FOREIGN KEY (learner_id) REFERENCES learners(learner_id),
    FOREIGN KEY (topic_id) REFERENCES topics(topic_id),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id),
    UNIQUE(learner_id, topic_id)
);
```

#### 4.1.5 Code Submissions Table

```sql
CREATE TABLE code_submissions (
    submission_id INTEGER PRIMARY KEY AUTOINCREMENT,
    learner_id TEXT REFERENCES learners(learner_id),
    topic_id TEXT REFERENCES topics(topic_id),
    session_id TEXT REFERENCES sessions(session_id),
    exercise_prompt TEXT NOT NULL,
    submitted_code TEXT NOT NULL,
    execution_result TEXT, -- JSON with output, errors, etc.
    ai_feedback TEXT,
    score INTEGER CHECK(score BETWEEN 0 AND 100),
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (learner_id) REFERENCES learners(learner_id),
    FOREIGN KEY (topic_id) REFERENCES topics(topic_id),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
);
```

#### 4.1.6 Conversations Table

```sql
CREATE TABLE conversations (
    conversation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT REFERENCES sessions(session_id),
    learner_id TEXT REFERENCES learners(learner_id),
    role TEXT CHECK(role IN ('user', 'assistant')),
    message TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES sessions(session_id),
    FOREIGN KEY (learner_id) REFERENCES learners(learner_id)
);
```

### 4.2 Python Data Models

```python
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional
from enum import Enum

class SkillLevel(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class TopicStatus(Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    NEEDS_REVIEW = "needs_review"

@dataclass
class Learner:
    learner_id: str
    name: str
    email: str
    skill_level: SkillLevel
    learning_goal: str
    created_at: datetime
    last_active: datetime
    total_sessions: int = 0
    total_topics_completed: int = 0

@dataclass
class Topic:
    topic_id: str
    topic_name: str
    category: str
    difficulty_level: int  # 1-10
    prerequisites: List[str]  # List of topic_ids
    description: str
    estimated_duration_minutes: int

@dataclass
class Progress:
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

@dataclass
class CodeSubmission:
    submission_id: int
    learner_id: str
    topic_id: str
    session_id: str
    exercise_prompt: str
    submitted_code: str
    execution_result: Dict
    ai_feedback: str
    score: int
    submitted_at: datetime

@dataclass
class Session:
    session_id: str
    learner_id: str
    start_time: datetime
    current_topic: Optional[str] = None
    conversation_history: List[Dict] = field(default_factory=list)
    session_state: Dict = field(default_factory=dict)
    end_time: Optional[datetime] = None
    duration_minutes: int = 0
    topics_covered: List[str] = field(default_factory=list)

@dataclass
class ExecutionResult:
    success: bool
    output: str
    errors: str
    execution_time: float
    memory_used: int
```

### 4.3 Session State Schema

```python
# Stored as JSON in sessions.session_state column
{
    "current_phase": "teaching" | "practice" | "evaluation" | "chat",
    "current_topic_id": "string",
    "lesson_content": "markdown text",
    "exercise_prompt": "string",
    "attempts_remaining": 3,
    "weak_areas": ["topic_id_1", "topic_id_2"],
    "next_planned_topics": ["topic_id_3", "topic_id_4"],
    "adaptive_difficulty": 5,  # 1-10 scale
    "last_interaction": "ISO timestamp",
    "pending_feedback": "string or null"
}
```

---

## 5. Agent Architecture (CrewAI)

### 5.1 Agent Roles & Responsibilities

#### 5.1.1 Teacher Agent

**Role:** Content creator and primary instructor

**Responsibilities:**
- Generate lesson content dynamically
- Explain concepts with examples
- Adapt teaching style based on learner performance
- Answer conceptual questions

**Tools:**
- `generate_lesson(topic, skill_level, context)`
- `explain_concept(concept, depth_level)`
- `create_analogy(concept)`

**Prompt Template:**
```python
TEACHER_PROMPT = """
You are an expert Python instructor with 10+ years of teaching experience.
Your role is to teach {topic} to a {skill_level} learner.

Context: {learner_context}

Create a concise, engaging lesson (2-3 paragraphs) that:
1. Introduces the concept clearly
2. Provides 1-2 practical code examples
3. Highlights common pitfalls
4. Connects to previously learned topics: {prerequisites}

Keep explanations simple, use analogies, and be encouraging.
"""
```

#### 5.1.2 Evaluator Agent

**Role:** Code reviewer and feedback provider

**Responsibilities:**
- Execute learner's code safely
- Analyze correctness, efficiency, and style
- Provide constructive feedback
- Assign mastery scores

**Tools:**
- `execute_code(code, test_cases)`
- `analyze_code_quality(code)`
- `generate_feedback(execution_result, expected_output)`

**Prompt Template:**
```python
EVALUATOR_PROMPT = """
You are a patient coding mentor reviewing a {skill_level} learner's code.

Exercise: {exercise_prompt}
Learner's Code:
{submitted_code}

Execution Result:
{execution_result}

Provide feedback that:
1. Acknowledges what they did correctly
2. Identifies logical/syntactic errors (if any)
3. Suggests ONE specific improvement
4. Encourages next steps

Tone: Supportive, educational, not critical.
Score their solution 0-100 based on correctness and approach.
"""
```

#### 5.1.3 Curriculum Designer Agent

**Role:** Learning path architect

**Responsibilities:**
- Plan topic sequence based on skill level
- Identify prerequisite gaps
- Adapt difficulty dynamically
- Recommend next topics

**Tools:**
- `get_learning_path(skill_level, goal)`
- `check_prerequisites(topic, learner_progress)`
- `recommend_next_topic(current_progress)`

**Logic:**
```python
def recommend_next_topic(learner_id: str) -> str:
    progress = db.get_progress(learner_id)
    completed_topics = [p.topic_id for p in progress if p.status == 'completed']
    weak_topics = [p.topic_id for p in progress if p.mastery_score < 70]
    
    # Priority 1: Review weak topics
    if weak_topics:
        return weak_topics[0]
    
    # Priority 2: Next in curriculum with met prerequisites
    next_topic = curriculum.get_next_topic(completed_topics)
    return next_topic
```

#### 5.1.4 Memory Manager Agent

**Role:** Context and state maintainer

**Responsibilities:**
- Store session state
- Retrieve learner history
- Track progress metrics
- Enable context-aware interactions

**Tools:**
- `save_session_state(session)`
- `retrieve_context(learner_id, depth=10)`
- `update_progress(learner_id, topic_id, score)`

#### 5.1.5 Question Handler Agent

**Role:** Q&A specialist

**Responsibilities:**
- Answer off-topic or clarifying questions
- Provide syntax help
- Explain errors
- Maintain conversational flow

**Tools:**
- `answer_question(question, context)`
- `explain_error(error_message, code)`

### 5.2 Agent Communication Flow

```
┌──────────┐
│  User    │
│  Input   │
└─────┬────┘
      │
      v
┌─────────────────────────────────────────┐
│      Session Manager / Router           │
│  (Determines intent & routes to agent)  │
└──┬───────┬───────┬──────────┬──────────┘
   │       │       │          │
   │       │       │          │
   v       v       v          v
┌──────┐ ┌───────┐ ┌──────┐ ┌────────────┐
│Teacher│ │Eval.  │ │Curric│ │Question    │
│Agent  │ │Agent  │ │Agent │ │Handler     │
└───┬───┘ └───┬───┘ └───┬──┘ └──────┬─────┘
    │         │         │           │
    └─────────┴─────────┴───────────┘
                  │
                  v
    ┌─────────────────────────┐
    │   Memory Manager Agent  │
    │  (Logs & Retrieves)     │
    └────────────┬────────────┘
                 │
                 v
    ┌─────────────────────────┐
    │      Database Layer     │
    └─────────────────────────┘
```

### 5.3 CrewAI Implementation Structure

```python
from crewai import Agent, Task, Crew, Process
from langchain_google_genai import ChatGoogleGenerativeAI

# Initialize LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash-exp",
    temperature=0.7,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# Define Agents
teacher_agent = Agent(
    role="Python Instructor",
    goal="Teach Python concepts effectively to learners",
    backstory=TEACHER_PROMPT,
    llm=llm,
    verbose=True,
    allow_delegation=False
)

evaluator_agent = Agent(
    role="Code Reviewer",
    goal="Evaluate learner code and provide constructive feedback",
    backstory=EVALUATOR_PROMPT,
    llm=llm,
    verbose=True,
    allow_delegation=False
)

curriculum_agent = Agent(
    role="Curriculum Designer",
    goal="Design optimal learning paths for learners",
    backstory="Expert in pedagogical sequencing",
    llm=llm,
    verbose=True,
    allow_delegation=False
)

memory_agent = Agent(
    role="Memory Manager",
    goal="Maintain learner context and progress",
    backstory="State management specialist",
    llm=llm,
    verbose=True,
    allow_delegation=False
)

question_agent = Agent(
    role="Q&A Assistant",
    goal="Answer learner questions clearly",
    backstory="Patient tutor who loves questions",
    llm=llm,
    verbose=True,
    allow_delegation=False
)

# Create Crew
tutor_crew = Crew(
    agents=[teacher_agent, evaluator_agent, curriculum_agent, 
            memory_agent, question_agent],
    process=Process.sequential,  # Can be changed to hierarchical
    verbose=True
)
```

---

## 6. API Integrations

### 6.1 Google Gemini Flash API

**Endpoint:** `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent`

**Authentication:** API Key (stored in `.env`)

**Rate Limits:**
- Free tier: 15 requests/minute, 1500 requests/day
- Paid tier: 360 requests/minute

**Request Structure:**
```python
import google.generativeai as genai

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

model = genai.GenerativeModel('gemini-2.0-flash-exp')

response = model.generate_content(
    prompt,
    generation_config=genai.types.GenerationConfig(
        temperature=0.7,
        max_output_tokens=2048,
        top_p=0.95
    ),
    safety_settings={
        genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT: genai.types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
    }
)
```

**Error Handling:**
```python
try:
    response = model.generate_content(prompt)
except google.generativeai.types.GenerationError as e:
    logger.error(f"Gemini API error: {e}")
    return fallback_response()
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    return error_response()
```

### 6.2 CrewAI Framework API

**Installation:**
```bash
pip install crewai crewai-tools
```

**Key Methods:**
```python
# Task Creation
task = Task(
    description="Generate a lesson on Python loops for beginners",
    agent=teacher_agent,
    expected_output="Lesson content with examples"
)

# Crew Execution
result = crew.kickoff(inputs={"topic": "loops", "level": "beginner"})
```

---

## 7. Workflow & Sequence Diagrams

### 7.1 Session Initialization Flow

```
┌────────┐                                           ┌──────────────┐
│Learner │                                           │SessionManager│
└───┬────┘                                           └──────┬───────┘
    │                                                       │
    │  1. Start Session (skill_level, goal)               │
    ├──────────────────────────────────────────────────────>│
    │                                                       │
    │                                                       │ 2. Check existing session
    │                                                       ├──────────────┐
    │                                                       │              │
    │                                                       │<─────────────┘
    │                                                       │
    │                                                       │ 3. Query learner data
    │                                                       │
    │                                                       v
    │                                                ┌──────────────┐
    │                                                │  Database    │
    │                                                └──────┬───────┘
    │                                                       │
    │                                                       │ 4. Return progress
    │                                                       │
    │                                                       v
    │                                          ┌────────────────────────┐
    │                                          │  Curriculum Agent      │
    │                                          └──────────┬─────────────┘
    │                                                     │
    │                                                     │ 5. Generate learning path
    │                                                     │
    │  6. Welcome message + first topic                  │
    │<───────────────────────────────────────────────────┤
    │                                                     │
    v                                                     v
```

### 7.2 Teaching Cycle Flow

```
┌────────┐  ┌──────────────┐  ┌─────────┐  ┌──────────┐  ┌────────┐
│Learner │  │Teacher Agent │  │Evaluator│  │Curriculum│  │Database│
└───┬────┘  └──────┬───────┘  └────┬────┘  └────┬─────┘  └───┬────┘
    │              │               │            │            │
    │              │ 1. Generate   │            │            │
    │              │    Lesson     │            │            │
    │              ├───────────────>│            │            │
    │              │               │            │            │
    │ 2. Lesson    │               │            │            │
    │<─────────────┤               │            │            │
    │              │               │            │            │
    │              │ 3. Present    │            │            │
    │              │    Exercise   │            │            │
    │<─────────────┤               │            │            │
    │              │               │            │            │
    │ 4. Submit    │               │            │            │
    │    Code      │               │            │            │
    ├──────────────────────────────>│            │            │
    │              │               │            │            │
    │              │               │ 5. Execute │            │
    │              │               │    & Grade │            │
    │              │               ├────────────┤            │
    │              │               │            │            │
    │              │ 6. Feedback   │            │            │
    │<──────────────────────────────┤            │            │
    │              │               │            │            │
    │              │               │ 7. Update  │            │
    │              │               │   Progress │            │
    │              │               ├────────────────────────>│
    │              │               │            │            │
    │              │               │            │ 8. Next    │
    │              │               │            │   Topic?   │
    │              │               │            ├────────────┤
    │              │               │            │            │
    │              │ 9. New Topic  │            │            │
    │              │    or Review  │            │            │
    │<─────────────┼───────────────┴────────────┤            │
    │              │               │            │            │
    v              v               v            v            v
```

### 7.3 Code Evaluation Flow

```python
def evaluate_submission(submission: CodeSubmission) -> EvaluationResult:
    # 1. Pre-execution validation
    validation = validate_code(submission.code)
    if not validation.is_safe:
        return EvaluationResult(
            score=0,
            feedback="Code contains unsafe operations",
            execution_result=None
        )
    
    # 2. Execute in sandbox
    execution_result = sandbox.execute(submission.code)
    
    # 3. Compare with expected output
    correctness_score = compare_output(
        execution_result.output,
        submission.expected_output
    )
    
    # 4. LLM-based code quality analysis
    quality_analysis = evaluator_agent.analyze(
        code=submission.code,
        execution_result=execution_result,
        exercise_context=submission.exercise_prompt
    )
    
    # 5. Calculate final score
    final_score = (correctness_score * 0.7) + (quality_analysis.score * 0.3)
    
    # 6. Generate feedback
    feedback = evaluator_agent.generate_feedback(
        score=final_score,
        issues=quality_analysis.issues,
        strengths=quality_analysis.strengths
    )
    
    return EvaluationResult(
        score=final_score,
        feedback=feedback,
        execution_result=execution_result,
        quality_metrics=quality_analysis.metrics
    )
```

---

## 8. Security Design

### 8.1 Code Execution Security

**Sandboxing Strategy:**

```python
import subprocess
import resource
import signal

def execute_in_sandbox(code: str, timeout: int = 5) -> ExecutionResult:
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(code)
        temp_file = f.name
    
    try:
        # Set resource limits (Linux only)
        def set_limits():
            # CPU time limit
            resource.setrlimit(resource.RLIMIT_CPU, (timeout, timeout))
            # Memory limit (100MB)
            resource.setrlimit(resource.RLIMIT_AS, (100 * 1024 * 1024, 100 * 1024 * 1024))
        
        # Execute with restrictions
        result = subprocess.run(
            ['python', temp_file],
            capture_output=True,
            text=True,
            timeout=timeout,
            preexec_fn=set_limits  # Unix only
        )
        
        return ExecutionResult(
            success=result.returncode == 0,
            output=result.stdout,
            errors=result.stderr,
            execution_time=timeout
        )
    
    except subprocess.TimeoutExpired:
        return ExecutionResult(
            success=False,
            output="",
            errors="Execution timeout (5 seconds exceeded)",
            execution_time=timeout
        )
    
    finally:
        os.unlink(temp_file)
```

**Import Restrictions:**

```python
import ast

FORBIDDEN_IMPORTS = [
    'os', 'sys', 'subprocess', 'eval', 'exec', '__import__',
    'open', 'file', 'input', 'compile', 'globals', 'locals'
]

def validate_code(code: str) -> ValidationResult:
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return ValidationResult(is_safe=False, error=str(e))
    
    for node in ast.walk(tree):
        # Check imports
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name in FORBIDDEN_IMPORTS:
                    return ValidationResult(
                        is_safe=False,
                        error=f"Import '{alias.name}' not allowed"
                    )
        
        # Check forbidden functions
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                if node.func.id in FORBIDDEN_IMPORTS:
                    return ValidationResult(
                        is_safe=False,
                        error=f"Function '{node.func.id}' not allowed"
                    )
    
    return ValidationResult(is_safe=True, error=None)
```

### 8.2 API Key Security

- Store keys in `.env` file (not committed to git)
- Use environment variables in production
- Rotate keys periodically
- Implement rate limiting

```python
# .env
GOOGLE_API_KEY=your_key_here

# config.py
from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    if not GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY not found in environment")
```

### 8.3 Data Privacy

- No PII stored without consent
- Session data encrypted at rest
- GDPR compliance for user data deletion
- Audit logs for data access

---

## 9. Performance Considerations

### 9.1 Response Time Targets

| Operation              | Target Time | Max Time |
| ---------------------- | ----------- | -------- |
| Lesson generation      | < 2 seconds | 5 sec    |
| Code evaluation        | < 1 second  | 3 sec    |
| Database query         | < 100ms     | 500ms    |
| Session state save     | < 50ms      | 200ms    |
| UI interaction         | < 100ms     | 300ms    |

### 9.2 Optimization Strategies

**Caching:**
```python
from functools import lru_cache
import redis

# In-memory cache for curriculum
@lru_cache(maxsize=128)
def get_topic_details(topic_id: str) -> Topic:
    return db.query(Topic).filter_by(topic_id=topic_id).first()

# Redis cache for session state (optional)
redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cache_session(session_id: str, session: Session):
    redis_client.setex(
        f"session:{session_id}",
        3600,  # 1 hour TTL
        json.dumps(session.__dict__)
    )
```

**Database Indexing:**
```sql
CREATE INDEX idx_progress_learner ON progress(learner_id);
CREATE INDEX idx_progress_topic ON progress(topic_id);
CREATE INDEX idx_submissions_learner_topic ON code_submissions(learner_id, topic_id);
CREATE INDEX idx_conversations_session ON conversations(session_id);
```

**Async Operations:**
```python
import asyncio

async def generate_lesson_async(topic: str, level: str) -> str:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        None,
        teacher_agent.generate_lesson,
        topic,
        level
    )
```

### 9.3 Scalability

**Horizontal Scaling:**
- Stateless application design
- Session affinity via load balancer
- Database connection pooling

**Vertical Scaling:**
- 4GB RAM minimum for production
- 2 CPU cores minimum
- SSD for database storage

---

## 10. Deployment Architecture

### 10.1 Local Development

```yaml
# docker-compose.yml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "7860:7860"
    environment:
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
    volumes:
      - ./data:/app/data
    depends_on:
      - db
  
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: python_tutor
      POSTGRES_USER: tutor
      POSTGRES_PASSWORD: secret
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### 10.2 Production Deployment (Hugging Face Spaces)

```python
# app.py (Gradio interface)
import gradio as gr
import os

def create_interface():
    # Your Gradio interface code
    return demo

if __name__ == "__main__":
    demo = create_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
```

```yaml
# requirements.txt
gradio>=4.0.0
crewai>=0.1.0
google-generativeai>=0.3.0
langchain-google-genai>=0.0.5
sqlalchemy>=2.0.0
python-dotenv>=1.0.0
```

---

## 11. Technology Stack Details

### 11.1 Core Dependencies

```txt
# requirements.txt
# UI Framework
gradio==4.19.2

# AI & LLM
crewai==0.11.0
crewai-tools==0.2.6
google-generativeai==0.3.2
langchain==0.1.10
langchain-google-genai==0.0.6

# Database
sqlalchemy==2.0.25
alembic==1.13.1

# Utilities
python-dotenv==1.0.0
pydantic==2.5.3
python-dateutil==2.8.2

# Code Execution
astunparse==1.6.3

# Optional: Vector Store
faiss-cpu==1.7.4
chromadb==0.4.22

# Development
pytest==7.4.4
black==24.1.1
flake8==7.0.0
```

### 11.2 Project Structure

```
Python_Tutor_AI_Agent/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── docs/
│   ├── BRD.md
│   ├── SDD.md
│   └── API_DOCS.md
├── src/
│   ├── __init__.py
│   ├── main.py                 # Gradio app entry point
│   ├── config.py               # Configuration management
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── teacher_agent.py
│   │   ├── evaluator_agent.py
│   │   ├── curriculum_agent.py
│   │   ├── memory_agent.py
│   │   └── question_agent.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── data_models.py      # Pydantic/dataclass models
│   │   └── database.py         # SQLAlchemy models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── session_manager.py
│   │   ├── code_sandbox.py
│   │   ├── llm_service.py
│   │   └── curriculum_service.py
│   ├── database/
│   │   ├── __init__.py
│   │   ├── db_manager.py
│   │   ├── migrations/
│   │   └── seed_data.py
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── gradio_interface.py
│   │   └── components.py
│   └── utils/
│       ├── __init__.py
│       ├── logger.py
│       ├── validators.py
│       └── helpers.py
├── data/
│   ├── tutor.db               # SQLite database
│   ├── curriculum/
│   │   └── topics.json
│   └── sessions/
├── tests/
│   ├── __init__.py
│   ├── test_agents.py
│   ├── test_sandbox.py
│   ├── test_database.py
│   └── test_integration.py
└── scripts/
    ├── setup_db.py
    ├── seed_curriculum.py
    └── run_tests.sh
```

---

## 12. Error Handling & Logging

### 12.1 Logging Strategy

```python
# utils/logger.py
import logging
from logging.handlers import RotatingFileHandler
import os

def setup_logger(name: str, log_file: str, level=logging.INFO):
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    handler = RotatingFileHandler(
        log_file,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    handler.setFormatter(formatter)
    
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.addHandler(handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

# Usage
logger = setup_logger('python_tutor', 'logs/tutor.log')
```

### 12.2 Error Handling Patterns

```python
from typing import Union, Optional
from dataclasses import dataclass

@dataclass
class Result:
    success: bool
    data: Optional[any] = None
    error: Optional[str] = None

def safe_execute(func, *args, **kwargs) -> Result:
    try:
        result = func(*args, **kwargs)
        return Result(success=True, data=result)
    except Exception as e:
        logger.error(f"Error in {func.__name__}: {str(e)}", exc_info=True)
        return Result(success=False, error=str(e))

# Usage
result = safe_execute(teacher_agent.generate_lesson, topic="loops")
if result.success:
    display_lesson(result.data)
else:
    show_error_message(result.error)
```

### 12.3 Monitoring & Alerts

**Metrics to Track:**
- API request latency
- Database query times
- Code execution success rate
- User session duration
- Error rates by component

**Implementation (optional):**
```python
from prometheus_client import Counter, Histogram

# Metrics
lesson_generation_time = Histogram(
    'lesson_generation_seconds',
    'Time spent generating lessons'
)

code_execution_counter = Counter(
    'code_executions_total',
    'Total code executions',
    ['status']
)

# Usage
with lesson_generation_time.time():
    lesson = generate_lesson(topic)

code_execution_counter.labels(status='success').inc()
```

---

## 13. Testing Strategy

### 13.1 Unit Tests

```python
# tests/test_sandbox.py
import pytest
from src.services.code_sandbox import CodeSandbox

def test_simple_code_execution():
    sandbox = CodeSandbox()
    result = sandbox.execute("print('Hello World')")
    assert result.success == True
    assert "Hello World" in result.output

def test_timeout_handling():
    sandbox = CodeSandbox()
    result = sandbox.execute("while True: pass")
    assert result.success == False
    assert "timeout" in result.errors.lower()

def test_forbidden_import():
    sandbox = CodeSandbox()
    result = sandbox.execute("import os")
    assert result.success == False
    assert "not allowed" in result.errors
```

### 13.2 Integration Tests

```python
# tests/test_integration.py
def test_full_teaching_cycle(test_db, test_learner):
    # Initialize session
    session = session_manager.initialize_session(
        learner_id=test_learner.id,
        skill_level="beginner"
    )
    
    # Generate lesson
    lesson = teacher_agent.generate_lesson(
        topic="variables",
        learner=test_learner
    )
    assert lesson is not None
    
    # Simulate code submission
    submission = CodeSubmission(
        learner_id=test_learner.id,
        topic_id="variables",
        code="x = 5\nprint(x)"
    )
    
    # Evaluate
    result = evaluator_agent.evaluate(submission)
    assert result.score > 0
    
    # Check progress update
    progress = db.get_progress(test_learner.id, "variables")
    assert progress.mastery_score == result.score
```

---

## 14. Appendix

### 14.1 Curriculum Topic Tree

```json
{
  "beginner": {
    "basics": [
      {"id": "variables", "name": "Variables & Data Types", "prereqs": []},
      {"id": "operators", "name": "Operators", "prereqs": ["variables"]},
      {"id": "conditionals", "name": "If-Else Statements", "prereqs": ["operators"]},
      {"id": "loops", "name": "For & While Loops", "prereqs": ["conditionals"]},
      {"id": "lists", "name": "Lists", "prereqs": ["loops"]},
      {"id": "functions", "name": "Functions", "prereqs": ["lists"]},
      {"id": "strings", "name": "String Operations", "prereqs": ["variables"]},
      {"id": "dictionaries", "name": "Dictionaries", "prereqs": ["lists"]}
    ]
  },
  "intermediate": {
    "advanced_concepts": [
      {"id": "list_comp", "name": "List Comprehensions", "prereqs": ["lists", "loops"]},
      {"id": "lambda", "name": "Lambda Functions", "prereqs": ["functions"]},
      {"id": "modules", "name": "Modules & Imports", "prereqs": ["functions"]},
      {"id": "file_io", "name": "File Handling", "prereqs": ["strings"]},
      {"id": "exceptions", "name": "Exception Handling", "prereqs": ["functions"]},
      {"id": "oop_basics", "name": "Classes & Objects", "prereqs": ["functions", "dictionaries"]}
    ]
  },
  "advanced": {
    "data_science": [
      {"id": "numpy_intro", "name": "NumPy Basics", "prereqs": ["lists"]},
      {"id": "numpy_adv", "name": "NumPy Advanced", "prereqs": ["numpy_intro"]},
      {"id": "pandas_intro", "name": "Pandas Basics", "prereqs": ["dictionaries", "numpy_intro"]},
      {"id": "pandas_adv", "name": "Pandas Data Manipulation", "prereqs": ["pandas_intro"]},
      {"id": "matplotlib", "name": "Data Visualization", "prereqs": ["pandas_intro"]},
      {"id": "data_cleaning", "name": "Data Cleaning", "prereqs": ["pandas_adv"]},
      {"id": "ml_intro", "name": "Machine Learning Intro", "prereqs": ["pandas_adv", "matplotlib"]}
    ]
  }
}
```

---

## 15. Next Steps

1. **Phase 1 Implementation (Week 1-2):**
   - Set up project structure
   - Implement database schema
   - Create basic CrewAI agents
   - Integrate Gemini API

2. **Phase 2 Implementation (Week 3-4):**
   - Build code sandbox
   - Implement evaluation logic
   - Create Gradio UI
   - Session management

3. **Phase 3 Testing (Week 5):**
   - Unit tests for all components
   - Integration testing
   - User acceptance testing

4. **Phase 4 Deployment (Week 6):**
   - Deploy to Hugging Face Spaces
   - Performance optimization
   - Documentation finalization

---

**Document Version:** 1.0  
**Last Updated:** October 26, 2025  
**Author:** AI Systems Team  
**Status:** Ready for Implementation



