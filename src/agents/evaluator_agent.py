"""
Evaluator Agent - Responsible for evaluating learner code and providing feedback.
Combines code execution results with AI analysis for comprehensive feedback.
"""

from typing import Optional, Dict, Any, List
import json

from src.services.llm_service import llm_service
from src.services.code_sandbox import execute_code
from src.models.data_models import (
    CodeSubmission, ExecutionResult, EvaluationResult, SkillLevel
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


class EvaluatorAgent:
    """
    AI Evaluator Agent that grades code and provides constructive feedback.
    """
    
    EVALUATOR_SYSTEM_PROMPT = """You are a patient and constructive coding mentor who evaluates learner code submissions.

Your evaluation philosophy:
- Always start by acknowledging what the learner did correctly
- Be encouraging and supportive, never harsh or critical
- Identify issues clearly but gently
- Suggest ONE specific improvement at a time (don't overwhelm)
- Explain WHY something is wrong, not just THAT it's wrong
- Consider the learner's skill level in your feedback
- Celebrate progress and effort
- End with clear next steps

When evaluating code:
1. Check correctness (does it work?)
2. Check approach (is the logic sound?)
3. Check style (is it readable and Pythonic?)
4. Consider efficiency (only for intermediate/advanced)
"""
    
    def __init__(self):
        """Initialize the evaluator agent."""
        self.llm = llm_service
        logger.info("Evaluator Agent initialized")
    
    def detailed_code_review(
        self,
        code: str,
        exercise_prompt: str,
        skill_level: SkillLevel,
        topic: str
    ) -> Dict[str, Any]:
        """
        Perform detailed code review with multiple analysis dimensions.
        
        Args:
            code: The submitted code
            exercise_prompt: The exercise description
            skill_level: Learner's skill level
            topic: Current topic being learned
        
        Returns:
            Detailed review with multiple analysis categories
        """
        logger.info(f"Performing detailed code review for topic: {topic}")
        
        # Execute the code first
        execution_result = execute_code(code)
        
        prompt = f"""{self.EVALUATOR_SYSTEM_PROMPT}

**Learner Level:** {skill_level.value}
**Topic:** {topic}
**Exercise:** {exercise_prompt}

**Learner's Code:**
```python
{code}
```

**Execution Result:**
- Success: {execution_result.success}
- Output: {execution_result.output or '(no output)'}
- Errors: {execution_result.errors or 'None'}
- Execution time: {execution_result.execution_time:.3f}s

Please provide a comprehensive code review with the following analysis:

1. **Correctness Analysis** - Does the code work correctly?
2. **Logic Analysis** - Is the approach sound and logical?
3. **Style Analysis** - Is the code readable and Pythonic?
4. **Efficiency Analysis** - How efficient is the solution?
5. **Best Practices** - Does it follow Python best practices?
6. **Learning Progress** - What concepts are demonstrated?

Format as JSON:
{{
    "overall_score": 0-100,
    "is_correct": true/false,
    "analysis": {{
        "correctness": {{
            "score": 0-100,
            "description": "Analysis of correctness",
            "issues": ["issue1", "issue2"],
            "strengths": ["strength1", "strength2"]
        }},
        "logic": {{
            "score": 0-100,
            "description": "Analysis of logic and approach",
            "issues": ["issue1", "issue2"],
            "strengths": ["strength1", "strength2"]
        }},
        "style": {{
            "score": 0-100,
            "description": "Analysis of code style and readability",
            "issues": ["issue1", "issue2"],
            "strengths": ["strength1", "strength2"]
        }},
        "efficiency": {{
            "score": 0-100,
            "description": "Analysis of efficiency",
            "issues": ["issue1", "issue2"],
            "strengths": ["strength1", "strength2"]
        }},
        "best_practices": {{
            "score": 0-100,
            "description": "Analysis of Python best practices",
            "issues": ["issue1", "issue2"],
            "strengths": ["strength1", "strength2"]
        }}
    }},
    "learning_assessment": {{
        "concepts_demonstrated": ["concept1", "concept2"],
        "concepts_missing": ["concept1", "concept2"],
        "learning_level": "beginner/intermediate/advanced"
    }},
    "feedback": {{
        "encouraging_message": "Positive reinforcement",
        "main_improvement": "Most important thing to work on",
        "next_steps": "What to focus on next",
        "celebration": "What to celebrate"
    }},
    "suggestions": {{
        "code_improvements": ["suggestion1", "suggestion2"],
        "learning_resources": ["resource1", "resource2"],
        "practice_exercises": ["exercise1", "exercise2"]
    }}
}}

Be encouraging and constructive! Focus on learning and growth! 🎉
"""
        
        try:
            response = self.llm.generate(prompt)
            
            # Parse JSON response
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
            else:
                json_str = response
            
            review_data = json.loads(json_str)
            
            # Add execution result
            review_data["execution_result"] = {
                "success": execution_result.success,
                "output": execution_result.output,
                "errors": execution_result.errors,
                "execution_time": execution_result.execution_time
            }
            
            return review_data
            
        except Exception as e:
            logger.error(f"Error in detailed code review: {e}", exc_info=True)
            return {
                "overall_score": 0,
                "is_correct": False,
                "analysis": {},
                "learning_assessment": {},
                "feedback": {
                    "encouraging_message": "I had trouble analyzing your code, but keep trying! You're doing great! 🎉",
                    "main_improvement": "Let's work on understanding the basics",
                    "next_steps": "Practice more and ask questions",
                    "celebration": "You're putting in effort and that's what matters!"
                },
                "suggestions": {},
                "execution_result": {
                    "success": execution_result.success,
                    "output": execution_result.output,
                    "errors": execution_result.errors,
                    "execution_time": execution_result.execution_time
                }
            }
    
    def generate_code_suggestions(
        self,
        code: str,
        topic: str,
        skill_level: SkillLevel
    ) -> List[str]:
        """
        Generate specific code improvement suggestions.
        
        Args:
            code: The submitted code
            topic: Current topic being learned
            skill_level: Learner's skill level
        
        Returns:
            List of specific improvement suggestions
        """
        logger.info(f"Generating code suggestions for topic: {topic}")
        
        prompt = f"""{self.EVALUATOR_SYSTEM_PROMPT}

**Learner Level:** {skill_level.value}
**Topic:** {topic}

**Learner's Code:**
```python
{code}
```

Generate 3-5 specific, actionable suggestions to improve this code. Focus on:
1. Making the code more readable
2. Following Python best practices
3. Improving efficiency (if appropriate for skill level)
4. Adding error handling (if appropriate)
5. Making the code more maintainable

Format as a simple list of suggestions, each starting with a specific action:
- "Consider using list comprehension instead of a for loop"
- "Add comments to explain complex logic"
- "Use more descriptive variable names"

Be encouraging and specific! 🎉
"""
        
        try:
            response = self.llm.generate(prompt)
            
            # Extract suggestions from response
            suggestions = []
            lines = response.split('\n')
            
            for line in lines:
                line = line.strip()
                if line.startswith('- ') or line.startswith('• '):
                    suggestions.append(line[2:].strip())
                elif line and not line.startswith('#') and not line.startswith('**'):
                    suggestions.append(line)
            
            return suggestions[:5]  # Limit to 5 suggestions
            
        except Exception as e:
            logger.error(f"Error generating code suggestions: {e}", exc_info=True)
            return [
                "Keep practicing - you're doing great!",
                "Try to make your code more readable with better variable names",
                "Consider adding comments to explain your logic"
            ]
    
    def evaluate(
        self,
        code: str,
        exercise_prompt: str,
        skill_level: SkillLevel,
        topic: str,
        expected_output: Optional[str] = None,
        test_input: Optional[str] = None
    ) -> EvaluationResult:
        """
        Evaluate learner's code submission.
        
        Args:
            code: The submitted code
            exercise_prompt: The exercise description
            skill_level: Learner's skill level
            topic: Current topic being learned
            expected_output: Expected output (if any)
            test_input: Input data for testing (if any)
        
        Returns:
            EvaluationResult with score and feedback
        """
        logger.info(f"Evaluating code for topic: {topic}")
        
        # Execute the code
        execution_result = execute_code(code, input_data=test_input)
        
        # Build execution summary
        exec_summary = f"""
**Execution Result:**
- Success: {execution_result.success}
- Output: {execution_result.output or '(no output)'}
- Errors: {execution_result.errors or 'None'}
- Execution time: {execution_result.execution_time:.3f}s
"""
        
        # Prepare LLM evaluation prompt
        prompt = f"""{self.EVALUATOR_SYSTEM_PROMPT}

**Learner Level:** {skill_level.value}
**Topic:** {topic}
**Exercise:** {exercise_prompt}

**Learner's Code:**
```python
{code}
```

{exec_summary}

{f"**Expected Output:** {expected_output}" if expected_output else ""}

Please evaluate this submission and provide feedback as JSON:
{{
    "score": 0-100,
    "is_correct": true/false,
    "strengths": ["strength 1", "strength 2", ...],
    "issues": ["issue 1", "issue 2", ...],
    "feedback_message": "Encouraging message with specific guidance",
    "next_steps": "What they should focus on next",
    "key_improvement": "ONE most important thing to improve"
}}

**Scoring Guidelines:**
- 90-100: Excellent solution, correct and well-written
- 70-89: Good solution, correct but could be improved
- 50-69: Partially correct, has issues but shows understanding
- 30-49: Significant issues, needs major revision
- 0-29: Does not work or misunderstands the concept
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
                
                eval_data = json.loads(json_str)
                
                score = int(eval_data.get('score', 0))
                feedback = eval_data.get('feedback_message', '')
                
                # Add execution info to feedback if there were errors
                if not execution_result.success and execution_result.errors:
                    feedback = f"**Execution Error:**\n{execution_result.errors}\n\n{feedback}"
                
                result = EvaluationResult(
                    score=score,
                    feedback=feedback,
                    execution_result=execution_result,
                    strengths=eval_data.get('strengths', []),
                    improvements=eval_data.get('issues', []),
                    next_steps=eval_data.get('next_steps', ''),
                    is_passing=(score >= 70)
                )
                
                logger.info(f"Evaluation complete: score={score}, passing={result.is_passing}")
                return result
            
            except json.JSONDecodeError as e:
                logger.warning(f"Could not parse JSON evaluation: {e}")
                # Fallback evaluation
                return self._fallback_evaluation(execution_result, code, response)
        
        except Exception as e:
            logger.error(f"Error during evaluation: {e}", exc_info=True)
            return self._fallback_evaluation(execution_result, code, str(e))
    
    def _fallback_evaluation(
        self,
        execution_result: ExecutionResult,
        code: str,
        error_or_feedback: str
    ) -> EvaluationResult:
        """Create a fallback evaluation when JSON parsing fails."""
        # Simple heuristic scoring
        if execution_result.success:
            score = 75  # Assume decent if it runs
            feedback = f"✅ Your code runs successfully!\n\n{error_or_feedback}"
        else:
            score = 40  # Partial credit for trying
            feedback = f"❌ Your code has errors:\n{execution_result.errors}\n\n{error_or_feedback}"
        
        return EvaluationResult(
            score=score,
            feedback=feedback,
            execution_result=execution_result,
            is_passing=(score >= 70)
        )
    
    def analyze_error(self, error_message: str, code: str) -> str:
        """
        Analyze an error message and provide helpful explanation.
        
        Args:
            error_message: The error message
            code: The code that caused the error
        
        Returns:
            User-friendly explanation of the error
        """
        prompt = f"""You are a helpful Python tutor explaining an error to a learner.

**Error Message:**
{error_message}

**Code:**
```python
{code}
```

Explain this error in simple terms:
1. What went wrong?
2. Why did it happen?
3. How can they fix it?

Be encouraging and educational. Use analogies if helpful.
Keep it concise (2-3 short paragraphs).
"""
        
        try:
            return self.llm.generate(prompt)
        except Exception as e:
            logger.error(f"Error analyzing error: {e}", exc_info=True)
            return f"Error analysis failed: {str(e)}"
    
    def compare_with_solution(
        self,
        learner_code: str,
        reference_solution: str,
        exercise: str
    ) -> str:
        """
        Compare learner's code with a reference solution.
        
        Args:
            learner_code: Learner's submission
            reference_solution: An example correct solution
            exercise: Exercise description
        
        Returns:
            Comparison feedback
        """
        prompt = f"""Compare two solutions to the same exercise.

**Exercise:** {exercise}

**Learner's Code:**
```python
{learner_code}
```

**Reference Solution:**
```python
{reference_solution}
```

Provide a brief comparison:
- What did the learner do similarly?
- What was different?
- Are both approaches valid?
- Which aspects of the reference solution could they learn from?

Be encouraging and focus on learning, not on being "wrong."
"""
        
        try:
            return self.llm.generate(prompt)
        except Exception as e:
            logger.error(f"Error comparing solutions: {e}", exc_info=True)
            return "Could not generate comparison."


# Global evaluator agent instance
evaluator_agent = EvaluatorAgent()


__all__ = ['EvaluatorAgent', 'evaluator_agent']


