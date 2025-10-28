# 📚 API Reference

Internal API documentation for developers extending the Python Tutor system.

## Core Services

### LLM Service

#### `llm_service.generate(prompt: str) -> str`

Generate text using Gemini Flash.

```python
from src.services.llm_service import llm_service

response = llm_service.generate("Explain Python variables")
print(response)
```

**Parameters:**
- `prompt` (str): Input prompt for the LLM

**Returns:**
- `str`: Generated response text

---

### Code Sandbox

#### `sandbox.execute(code: str, input_data: Optional[str]) -> ExecutionResult`

Execute Python code in isolated sandbox.

```python
from src.services.code_sandbox import sandbox

result = sandbox.execute("print('Hello')")
print(result.output)  # "Hello\n"
print(result.success)  # True
```

**Parameters:**
- `code` (str): Python code to execute
- `input_data` (Optional[str]): Stdin input for the code

**Returns:**
- `ExecutionResult` object with fields:
  - `success` (bool): Whether execution succeeded
  - `output` (str): Stdout output
  - `errors` (str): Stderr errors
  - `execution_time` (float): Time in seconds
  - `memory_used` (int): Memory in bytes
  - `exit_code` (int): Process exit code

---

### Session Manager

#### `session_manager.initialize_session(...) -> Session`

Create a new learning session.

```python
from src.services.session_manager import session_manager
from src.models.data_models import SkillLevel

session = session_manager.initialize_session(
    learner_id="user123",
    name="Alice",
    skill_level=SkillLevel.BEGINNER,
    learning_goal="Learn Python"
)
```

**Parameters:**
- `learner_id` (str): Unique identifier for learner
- `name` (str): Learner's name
- `skill_level` (SkillLevel): BEGINNER, INTERMEDIATE, or ADVANCED
- `learning_goal` (str): Learning objective

**Returns:**
- `Session` object

#### `session_manager.start_lesson(session_id: str) -> Dict`

Start a new lesson for a session.

```python
result = session_manager.start_lesson(session.session_id)

print(result['topic_name'])      # "Variables and Data Types"
print(result['lesson_content'])  # Lesson markdown
print(result['exercise_prompt']) # Practice exercise
```

**Returns:**
- Dictionary with keys:
  - `status` (str): "lesson" or "completed"
  - `topic_name` (str): Name of the topic
  - `lesson_content` (str): Markdown-formatted lesson
  - `exercise_prompt` (str): Coding exercise
  - `hints` (List[str]): Hints for the exercise

#### `session_manager.submit_code(session_id: str, code: str) -> EvaluationResult`

Submit and evaluate learner's code.

```python
result = session_manager.submit_code(
    session_id=session.session_id,
    code="x = 5\nprint(x)"
)

print(result.score)      # 85
print(result.feedback)   # AI-generated feedback
print(result.is_passing) # True
```

**Returns:**
- `EvaluationResult` object

---

## AI Agents

### Teacher Agent

#### `teacher_agent.generate_lesson(...) -> LessonContent`

Generate a lesson for a topic.

```python
from src.agents.teacher_agent import teacher_agent
from src.models.data_models import SkillLevel

lesson = teacher_agent.generate_lesson(
    topic="for loops",
    skill_level=SkillLevel.BEGINNER,
    prerequisites=["conditionals"],
    context="Learner struggles with iteration"
)

print(lesson.content)          # Markdown lesson content
print(lesson.exercise_prompt)  # Practice exercise
print(lesson.hints)            # List of hints
```

**Parameters:**
- `topic` (str): Topic name
- `skill_level` (SkillLevel): Learner's level
- `prerequisites` (Optional[List[str]]): Completed topics
- `context` (Optional[str]): Additional context

**Returns:**
- `LessonContent` object

#### `teacher_agent.explain_concept(concept: str, depth_level: str) -> str`

Explain a concept or answer a question.

```python
explanation = teacher_agent.explain_concept(
    concept="What is a list?",
    depth_level="simple"  # "simple", "detailed", or "advanced"
)
```

---

### Evaluator Agent

#### `evaluator_agent.evaluate(...) -> EvaluationResult`

Evaluate code submission.

```python
from src.agents.evaluator_agent import evaluator_agent

result = evaluator_agent.evaluate(
    code="for i in range(5): print(i)",
    exercise_prompt="Print numbers 0-4",
    skill_level=SkillLevel.BEGINNER,
    topic="loops"
)

print(result.score)        # 90
print(result.feedback)     # Detailed feedback
print(result.strengths)    # ["Correct syntax", ...]
print(result.improvements) # ["Could add comments", ...]
```

**Parameters:**
- `code` (str): Submitted code
- `exercise_prompt` (str): Exercise description
- `skill_level` (SkillLevel): Learner's level
- `topic` (str): Current topic
- `expected_output` (Optional[str]): Expected output
- `test_input` (Optional[str]): Test input data

**Returns:**
- `EvaluationResult` object

---

### Curriculum Agent

#### `curriculum_agent.recommend_next_topic(...) -> Optional[str]`

Recommend next topic to study.

```python
from src.agents.curriculum_agent import curriculum_agent

next_topic = curriculum_agent.recommend_next_topic(
    completed_topics=["variables", "operators"],
    weak_topics=["loops"],
    current_topic="conditionals"
)

print(next_topic)  # "loops" (weak topic has priority)
```

**Parameters:**
- `completed_topics` (List[str]): Completed topic IDs
- `weak_topics` (Optional[List[str]]): Topics needing review
- `current_topic` (Optional[str]): Current topic ID

**Returns:**
- `str`: Topic ID to study next, or None if no topics available

#### `curriculum_agent.get_learning_path(...) -> List[str]`

Generate complete learning path.

```python
path = curriculum_agent.get_learning_path(
    skill_level=SkillLevel.BEGINNER,
    completed_topics=["variables"],
    weak_topics=[]
)

print(path)  # ["operators", "conditionals", "loops", ...]
```

---

## Data Models

### Session

```python
@dataclass
class Session:
    session_id: str
    learner_id: str
    start_time: datetime
    current_topic: Optional[str]
    current_phase: SessionPhase
    conversation_history: List[Dict[str, str]]
    session_state: Dict[str, Any]
    end_time: Optional[datetime]
    duration_minutes: int
    topics_covered: List[str]
```

### ExecutionResult

```python
@dataclass
class ExecutionResult:
    success: bool
    output: str
    errors: str
    execution_time: float
    memory_used: int
    exit_code: int
```

### EvaluationResult

```python
@dataclass
class EvaluationResult:
    score: int  # 0-100
    feedback: str
    execution_result: ExecutionResult
    strengths: List[str]
    improvements: List[str]
    next_steps: str
    is_passing: bool  # score >= 70
```

### LessonContent

```python
@dataclass
class LessonContent:
    topic_id: str
    topic_name: str
    skill_level: SkillLevel
    content: str  # Markdown
    examples: List[str]
    key_points: List[str]
    exercise_prompt: str
    expected_output: Optional[str]
    hints: List[str]
    generated_at: datetime
```

---

## Database Access

### Get Database Session

```python
from src.models.database import get_db_session

db = get_db_session()
try:
    # Query database
    learners = db.query(LearnerDB).all()
finally:
    db.close()
```

### Query Examples

```python
from src.models.database import (
    get_db_session, LearnerDB, ProgressDB, SessionDB
)

db = get_db_session()

# Get learner
learner = db.query(LearnerDB).filter_by(learner_id="user123").first()

# Get progress for a learner
progress = db.query(ProgressDB).filter_by(
    learner_id="user123",
    status="completed"
).all()

# Get recent sessions
sessions = db.query(SessionDB).filter_by(
    learner_id="user123"
).order_by(SessionDB.start_time.desc()).limit(10).all()

db.close()
```

---

## Configuration

### Access Settings

```python
from src.config import settings

print(settings.google_api_key)
print(settings.llm_temperature)
print(settings.code_timeout_seconds)
print(settings.database_url)
```

### Available Settings

- `google_api_key`: Google Gemini API key
- `llm_model`: Model name (default: "gemini-2.0-flash-exp")
- `llm_temperature`: Sampling temperature (0.0-1.0)
- `llm_max_tokens`: Maximum output tokens
- `code_timeout_seconds`: Code execution timeout
- `code_memory_limit_mb`: Memory limit for code execution
- `session_timeout_minutes`: Session timeout
- `auto_save_interval_seconds`: Auto-save interval

---

## Utilities

### Logging

```python
from src.utils.logger import setup_logger, get_logger

# Create new logger
logger = setup_logger('my_module', 'logs/my_module.log')

# Get existing logger
logger = get_logger('my_module')

# Log messages
logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
logger.critical("Critical message")
```

### Code Validation

```python
from src.utils.validators import validate_code

result = validate_code("import os")

print(result.is_safe)  # False
print(result.error)    # "Forbidden import: 'os'..."
print(result.warnings) # []
```

---

## Extension Points

### Adding New Topics

1. Edit `data/curriculum/topics.json`
2. Add new topic with required fields
3. Run `python scripts/setup_db.py` to update database

```json
{
  "id": "new_topic",
  "name": "New Topic Name",
  "difficulty": 5,
  "prereqs": ["prerequisite_topic"],
  "description": "Topic description",
  "duration": 30
}
```

### Custom Agents

Create custom agents by extending the base pattern:

```python
from src.services.llm_service import llm_service

class CustomAgent:
    def __init__(self):
        self.llm = llm_service
    
    def custom_method(self, input_data):
        prompt = f"Your custom prompt: {input_data}"
        response = self.llm.generate(prompt)
        return response
```

---

## Error Handling

All service methods follow this error handling pattern:

```python
from src.utils.logger import get_logger

logger = get_logger(__name__)

def some_method():
    try:
        # Operation
        result = operation()
        logger.info("Operation successful")
        return result
    except Exception as e:
        logger.error(f"Operation failed: {e}", exc_info=True)
        raise  # or return error response
```

---

## Testing

### Run Tests

```bash
# All tests
pytest tests/

# Specific test file
pytest tests/test_sandbox.py

# With coverage
pytest --cov=src tests/
```

### Write Tests

```python
import pytest
from src.services.code_sandbox import sandbox

def test_code_execution():
    result = sandbox.execute("print('test')")
    assert result.success is True
    assert "test" in result.output
```

---

For more examples, see the source code in `src/` directory.


