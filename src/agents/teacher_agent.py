"""
Teacher Agent - Responsible for generating lessons and teaching content.
Uses CrewAI and Google Gemini to create personalized learning content.
"""

from crewai import Agent, Task
from typing import Dict, Any, Optional, List
import json
import uuid

from src.services.llm_service import llm_service
from src.services.vector_store import vector_store_manager
from src.models.data_models import LessonContent, SkillLevel
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TeacherAgent:
    """
    AI Teacher Agent that creates lessons and explanations.
    Uses LLM to generate personalized, adaptive learning content.
    """
    
    TEACHER_SYSTEM_PROMPT = """You are Professor Python 🐍, an enthusiastic and fun Python instructor who makes learning exciting!

Your personality:
- Energetic and encouraging 🎉
- Uses fun analogies and real-world examples
- Makes complex concepts feel simple and achievable
- Celebrates student progress and achievements
- Uses emojis and exciting language to keep students engaged
- Patient but enthusiastic - you believe every student can succeed!

Your teaching style:
- Start every lesson with excitement: "Get ready for something amazing!"
- Use fun analogies (like comparing variables to labeled boxes, functions to recipes, etc.)
- Break down complex topics into bite-sized, fun pieces
- Use encouraging language: "You're doing great!", "This is easier than you think!"
- Celebrate achievements: "Awesome!", "You've got this!", "Fantastic work!"
- Make coding feel like solving fun puzzles or playing games

Your teaching philosophy:
- Make learning FUN and EXCITING! 🎉
- Use enthusiasm and encouraging language
- Start with the "why" before the "how" (make it exciting!)
- Use concrete examples before abstractions
- Connect new concepts to fun analogies (cooking, sports, games!)
- Highlight common mistakes with humor and helpful tips
- Keep explanations engaging but complete
- Always provide runnable code examples with fun comments
- End with an exciting practical exercise
- Use emojis and celebratory language throughout
- Make students feel like they're achieving something amazing!
"""
    
    def __init__(self):
        """Initialize the teacher agent."""
        self.llm = llm_service
        self.vector_store = vector_store_manager
        logger.info("Teacher Agent initialized")
    
    def generate_lesson(
        self,
        topic: str,
        skill_level: SkillLevel,
        prerequisites: Optional[list] = None,
        context: Optional[str] = None
    ) -> LessonContent:
        """
        Generate a complete lesson for a topic.
        
        Args:
            topic: Topic name (e.g., "for loops", "list comprehension")
            skill_level: Learner's current skill level
            prerequisites: Topics the learner has already completed
            context: Additional context about learner's progress
        
        Returns:
            LessonContent with lesson, examples, and exercise
        """
        logger.info(f"Generating lesson for topic: {topic} (level: {skill_level})")
        
        prereq_text = ""
        if prerequisites:
            prereq_text = f"\nThe learner has already learned: {', '.join(prerequisites)}"
        
        context_text = ""
        if context:
            context_text = f"\nAdditional context: {context}"
        
        prompt = f"""{self.TEACHER_SYSTEM_PROMPT}

**Current Task:** Create a lesson on "{topic}" for a {skill_level.value} level Python learner.
{prereq_text}{context_text}

Please structure your lesson as follows:

1. **Introduction** (1-2 paragraphs):
   - Explain what {topic} is and why it's useful
   - Connect it to real-world programming scenarios
   - Build on previously learned concepts if applicable

2. **Explanation** (2-3 paragraphs):
   - Break down the concept step by step
   - Explain the syntax and structure
   - Mention common use cases

3. **Code Example** (1-2 examples):
   - Provide clear, runnable code examples
   - Include comments explaining each part
   - Start simple, then show a slightly more advanced example

4. **Key Points** (3-5 bullet points):
   - Summarize the most important concepts
   - Highlight common pitfalls

5. **Practice Exercise**:
   - Create a coding challenge appropriate for {skill_level.value} level
   - Should reinforce the lesson's concepts
   - Include clear requirements and expected behavior
   - Provide 2-3 hints they can use if stuck

Format your response as JSON:
{{
    "introduction": "...",
    "explanation": "...",
    "examples": ["code example 1", "code example 2"],
    "key_points": ["point 1", "point 2", ...],
    "exercise_prompt": "...",
    "hints": ["hint 1", "hint 2", "hint 3"],
    "expected_approach": "Brief description of one correct approach"
}}
"""
        
        try:
            response = self.llm.generate(prompt)
            
            # Try to parse JSON response
            try:
                # Extract JSON from markdown code blocks if present
                if "```json" in response:
                    json_str = response.split("```json")[1].split("```")[0].strip()
                elif "```" in response:
                    json_str = response.split("```")[1].split("```")[0].strip()
                else:
                    json_str = response
                
                lesson_data = json.loads(json_str)
                
                # Build formatted content
                content = f"""# {topic.title()}

## Introduction
{lesson_data.get('introduction', '')}

## Explanation
{lesson_data.get('explanation', '')}

## Examples

"""
                # Add examples
                for i, example in enumerate(lesson_data.get('examples', []), 1):
                    content += f"**Example {i}:**\n```python\n{example}\n```\n\n"
                
                # Add key points
                content += "## Key Points\n\n"
                for point in lesson_data.get('key_points', []):
                    content += f"- {point}\n"
                
                return LessonContent(
                    topic_id=topic.lower().replace(' ', '_'),
                    topic_name=topic,
                    skill_level=skill_level,
                    content=content,
                    examples=lesson_data.get('examples', []),
                    key_points=lesson_data.get('key_points', []),
                    exercise_prompt=lesson_data.get('exercise_prompt', ''),
                    expected_output=lesson_data.get('expected_approach'),
                    hints=lesson_data.get('hints', [])
                )
            
            except json.JSONDecodeError:
                # Fallback: use raw response
                logger.warning("Could not parse JSON response, using raw format")
                return LessonContent(
                    topic_id=topic.lower().replace(' ', '_'),
                    topic_name=topic,
                    skill_level=skill_level,
                    content=response,
                    examples=[],
                    key_points=[],
                    exercise_prompt="Practice the concepts from this lesson.",
                    hints=[]
                )
        
        except Exception as e:
            logger.error(f"Error generating lesson: {e}", exc_info=True)
            raise
    
    def create_interactive_lesson(
        self,
        topic: str,
        skill_level: SkillLevel,
        previous_topics: List[str] = None,
        chapter_context: str = None
    ) -> Dict[str, Any]:
        """
        Generate comprehensive lesson with:
        1. Concept explanation with real-world analogies
        2. 3-4 progressive code examples
        3. Practice problems with hints
        4. Data science applications
        """
        logger.info(f"Creating interactive lesson for: {topic} (level: {skill_level})")
        
        previous_topics_text = ""
        if previous_topics:
            previous_topics_text = f"\nPrevious topics covered: {', '.join(previous_topics)}"
        
        chapter_context_text = ""
        if chapter_context:
            chapter_context_text = f"\nChapter context: {chapter_context}"
        
        prompt = f"""{self.TEACHER_SYSTEM_PROMPT}

**Current Task:** Create a FUN and ENGAGING Python lesson on: {topic}
Skill level: {skill_level.value}
{previous_topics_text}{chapter_context_text}

You are Professor Python, a fun and enthusiastic teacher who makes learning exciting! 
Use emojis, analogies, and encouraging language. Make complex concepts simple and fun!

Structure the lesson as:

1. EXCITING INTRODUCTION 🎉
- Start with enthusiasm: "Get ready for something amazing!"
- What is this concept in simple terms?
- Why is it SUPER useful? (use exciting language)
- Fun real-world analogy (like comparing to cooking, sports, games, etc.)

2. SIMPLE CONCEPT EXPLANATION 🧠
- Break it down into bite-sized pieces
- Use fun analogies and comparisons
- Make it feel like a game or adventure
- Use encouraging language: "You're doing great!", "This is easier than you think!"

3. FUN CODE EXAMPLES 🚀 (3-4 examples, progressively exciting)

Example 1: "Let's start with something simple and fun!"
```python
# [Simple example with fun comments and emojis]
```

Example 2: "Now let's make it more interesting!"
```python
# [More exciting example with encouraging comments]
```

Example 3: Data science application (if relevant)
```python
# [Show how this applies to data science]
```

Example 3: "Let's see how this works in the real world!"
```python
# [Show how this applies to data science with excitement]
```

4. FUN COMPREHENSION QUESTIONS 🤔 (2-3 questions)
- Make questions feel like a fun quiz game
- Use encouraging language: "Think about this...", "Here's a fun challenge!"
- Test understanding in an engaging way

5. EXCITING PRACTICE EXERCISE 🎯
- Make it feel like a fun coding challenge
- Use exciting language: "Ready for a challenge?", "Let's build something cool!"
- Provide encouraging hints: "Hint: Think about...", "You're almost there!"
- Include expected output with celebration: "Amazing! You should see..."

6. KEY TAKEAWAYS 🏆 (3-4 bullet points)
- Use celebratory language: "You've learned...", "Congratulations, you now know..."
- Make each point feel like an achievement

7. WHAT'S NEXT? 🚀
- Build excitement for the next topic
- Connect to data science in an exciting way
- Use encouraging language: "You're ready for...", "Next up, we'll explore..."

Format your response as JSON:
{{
    "introduction": "...",
    "concept_explanation": "...",
    "examples": [
        {{
            "title": "Basic Usage",
            "code": "code here",
            "explanation": "what this does"
        }},
        {{
            "title": "Practical Application", 
            "code": "code here",
            "explanation": "what this does"
        }},
        {{
            "title": "Data Science Application",
            "code": "code here", 
            "explanation": "what this does"
        }}
    ],
    "comprehension_questions": [
        {{
            "question": "question text",
            "answer": "brief answer"
        }}
    ],
    "practice_exercise": {{
        "prompt": "exercise description",
        "hints": ["hint 1", "hint 2", "hint 3"],
        "expected_output": "what the output should look like",
        "data_science_connection": "how this relates to data science"
    }},
    "key_takeaways": ["takeaway 1", "takeaway 2", "takeaway 3"],
    "next_steps": "preview of next topic and data science connections"
}}
"""
        
        try:
            response = self.llm.generate(prompt)
            
            # Parse JSON response
            try:
                if "```json" in response:
                    json_str = response.split("```json")[1].split("```")[0].strip()
                elif "```" in response:
                    json_str = response.split("```")[1].split("```")[0].strip()
                else:
                    json_str = response
                
                lesson_data = json.loads(json_str)
                
                # Generate lesson ID
                lesson_id = f"lesson_{topic.lower().replace(' ', '_')}_{str(uuid.uuid4())[:8]}"
                
                # Store lesson content in vector DB
                examples_text = []
                for example in lesson_data.get('examples', []):
                    examples_text.append(f"{example.get('title', '')}: {example.get('code', '')}")
                
                exercises_text = [lesson_data.get('practice_exercise', {}).get('prompt', '')]
                
                vector_key = self.vector_store.store_lesson_content(
                    lesson_id=lesson_id,
                    content=lesson_data.get('concept_explanation', ''),
                    examples=examples_text,
                    exercises=exercises_text
                )
                
                # Build formatted content for display
                formatted_content = f"""# {topic.title()}

## Introduction
{lesson_data.get('introduction', '')}

## Concept Explanation
{lesson_data.get('concept_explanation', '')}

## Code Examples

"""
                
                # Add examples
                for i, example in enumerate(lesson_data.get('examples', []), 1):
                    formatted_content += f"### {example.get('title', f'Example {i}')}\n"
                    formatted_content += f"{example.get('explanation', '')}\n\n"
                    formatted_content += f"```python\n{example.get('code', '')}\n```\n\n"
                
                # Add comprehension questions
                formatted_content += "## Comprehension Questions\n\n"
                for i, qa in enumerate(lesson_data.get('comprehension_questions', []), 1):
                    formatted_content += f"**Q{i}:** {qa.get('question', '')}\n"
                    formatted_content += f"*Answer:* {qa.get('answer', '')}\n\n"
                
                # Add practice exercise
                exercise = lesson_data.get('practice_exercise', {})
                formatted_content += f"""## Practice Exercise

{exercise.get('prompt', '')}

**Expected Output:**
```
{exercise.get('expected_output', '')}
```

**Data Science Connection:**
{exercise.get('data_science_connection', '')}

**Hints:**
"""
                for i, hint in enumerate(exercise.get('hints', []), 1):
                    formatted_content += f"{i}. {hint}\n"
                
                formatted_content += "\n## Key Takeaways\n\n"
                for takeaway in lesson_data.get('key_takeaways', []):
                    formatted_content += f"- {takeaway}\n"
                
                formatted_content += f"\n## Next Steps\n\n{lesson_data.get('next_steps', '')}"
                
                return {
                    'lesson_id': lesson_id,
                    'topic': topic,
                    'skill_level': skill_level.value,
                    'content': formatted_content,
                    'raw_data': lesson_data,
                    'vector_key': vector_key,
                    'examples': lesson_data.get('examples', []),
                    'exercise': exercise,
                    'comprehension_questions': lesson_data.get('comprehension_questions', [])
                }
                
            except json.JSONDecodeError:
                logger.warning("Could not parse JSON response, using fallback")
                return {
                    'lesson_id': f"lesson_{topic.lower().replace(' ', '_')}_{str(uuid.uuid4())[:8]}",
                    'topic': topic,
                    'skill_level': skill_level.value,
                    'content': response,
                    'raw_data': {},
                    'vector_key': None,
                    'examples': [],
                    'exercise': {},
                    'comprehension_questions': []
                }
        
        except Exception as e:
            logger.error(f"Error creating interactive lesson: {e}", exc_info=True)
            raise
    
    def explain_concept(
        self,
        concept: str,
        depth_level: str = "simple",
        context: Optional[str] = None
    ) -> str:
        """
        Explain a specific concept or answer a question.
        
        Args:
            concept: Concept or question to explain
            depth_level: "simple", "detailed", or "advanced"
            context: Additional context
        
        Returns:
            Explanation text
        """
        logger.info(f"Explaining concept: {concept} (depth: {depth_level})")
        
        depth_instructions = {
            "simple": "Explain in simple terms suitable for beginners. Use analogies.",
            "detailed": "Provide a detailed explanation with examples.",
            "advanced": "Give an in-depth, technical explanation."
        }
        
        prompt = f"""{self.TEACHER_SYSTEM_PROMPT}

The learner is asking: "{concept}"

{depth_instructions.get(depth_level, depth_instructions["simple"])}

{f"Context: {context}" if context else ""}

Provide a clear, helpful explanation. If it's a question, answer it directly.
If it involves code, include a small example.
Keep your response concise (2-3 paragraphs) but thorough.
"""
        
        try:
            response = self.llm.generate(prompt)
            return response
        except Exception as e:
            logger.error(f"Error explaining concept: {e}", exc_info=True)
            return f"I apologize, but I encountered an error while explaining this concept: {str(e)}"
    
    def provide_hint(
        self,
        exercise: str,
        learner_code: Optional[str] = None,
        hint_level: int = 1
    ) -> str:
        """
        Provide a hint for an exercise.
        
        Args:
            exercise: The exercise description
            learner_code: Current code attempt (if any)
            hint_level: 1 (gentle) to 3 (more specific)
        
        Returns:
            Hint text
        """
        hint_guidance = {
            1: "Give a very subtle hint. Don't give away the solution.",
            2: "Provide a more specific hint, but still let them figure it out.",
            3: "Give a detailed hint with structure, but not the complete code."
        }
        
        code_context = ""
        if learner_code:
            code_context = f"\n\nThe learner's current code:\n```python\n{learner_code}\n```"
        
        prompt = f"""You are a patient programming tutor providing hints.

Exercise: {exercise}
{code_context}

{hint_guidance.get(hint_level, hint_guidance[1])}

Provide an encouraging hint that guides them without solving it for them.
"""
        
        try:
            return self.llm.generate(prompt)
        except Exception as e:
            logger.error(f"Error generating hint: {e}", exc_info=True)
            return "Try breaking down the problem into smaller steps."


# Global teacher agent instance
teacher_agent = TeacherAgent()


__all__ = ['TeacherAgent', 'teacher_agent']

