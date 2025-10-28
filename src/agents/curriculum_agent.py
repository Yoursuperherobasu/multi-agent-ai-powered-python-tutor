"""
Curriculum Agent - Responsible for planning learning paths and topic sequencing.
Determines what the learner should study next based on their progress.
Uses a structured 30-day Python learning curriculum.
"""

from typing import List, Dict, Optional, Set
import json
from pathlib import Path

from src.models.data_models import SkillLevel, Topic, TopicStatus
from src.utils.logger import get_logger
from src.config import settings
from src.curriculum.thirty_day_plan import get_curriculum, get_day_lesson, get_next_lesson

logger = get_logger(__name__)


class CurriculumAgent:
    """
    AI Curriculum Agent that designs optimal learning paths using 30-day structured curriculum.
    """
    
    def __init__(self):
        """
        Initialize curriculum agent with 30-day Python learning plan.
        """
        self.curriculum_data = get_curriculum()
        self.current_day = 1  # Track current learning day
        logger.info(f"Curriculum Agent initialized with 30-day Python learning plan")
    
    def get_current_lesson(self, learner_day: int = None) -> Optional[Dict]:
        """
        Get the current lesson for the learner.
        
        Args:
            learner_day: Current day of learning (1-30)
        
        Returns:
            Lesson data for the current day
        """
        day = learner_day or self.current_day
        lesson = get_day_lesson(day)
        if lesson:
            logger.info(f"Retrieved lesson for day {day}: {lesson['topic']}")
        return lesson
    
    def get_next_lesson_for_learner(self, learner_day: int) -> Optional[Dict]:
        """
        Get the next lesson for the learner.
        
        Args:
            learner_day: Current day of learning
        
        Returns:
            Next lesson data
        """
        next_lesson = get_next_lesson(learner_day)
        if next_lesson:
            logger.info(f"Next lesson for day {learner_day + 1}: {next_lesson['topic']}")
        return next_lesson
    
    def recommend_next_topic(
        self,
        completed_topics: List[str] = None,
        weak_topics: Optional[List[str]] = None,
        current_topic: Optional[str] = None
    ) -> Optional[str]:
        """
        Recommend the next topic based on 30-day curriculum progression.
        
        Args:
            completed_topics: List of completed topics (not used in 30-day plan)
            weak_topics: Topics that need review (not used in 30-day plan)
            current_topic: Current topic (not used in 30-day plan)
        
        Returns:
            Topic name for the next lesson
        """
        # In the 30-day plan, we follow sequential progression
        # This method is kept for compatibility but returns None
        # The actual lesson selection is handled by get_current_lesson()
        return None
    
    def get_topic(self, topic_name: str) -> Optional[Dict]:
        """
        Get topic by name from the 30-day curriculum.
        
        Args:
            topic_name: Name of the topic
        
        Returns:
            Topic data if found
        """
        for week_data in self.curriculum_data.values():
            for lesson in week_data["days"]:
                if lesson["topic"].lower() == topic_name.lower():
                    return lesson
        return None
    
    def get_all_topics(self) -> List[str]:
        """
        Get all topic names from the 30-day curriculum.
        
        Returns:
            List of all topic names
        """
        topics = []
        for week_data in self.curriculum_data.values():
            for lesson in week_data["days"]:
                topics.append(lesson["topic"])
        return topics
    
    def get_curriculum_overview(self) -> Dict:
        """
        Get overview of the 30-day curriculum.
        
        Returns:
            Curriculum overview with weeks and topics
        """
        overview = {}
        for week_key, week_data in self.curriculum_data.items():
            overview[week_key] = {
                "title": week_data["title"],
                "topics": [lesson["topic"] for lesson in week_data["days"]]
            }
        return overview
    
    def get_learning_progress(self, completed_days: int) -> Dict:
        """
        Get learning progress based on completed days.
        
        Args:
            completed_days: Number of days completed
        
        Returns:
            Progress information
        """
        total_days = 30
        completion_rate = (completed_days / total_days) * 100
        
        # Get current week
        current_week = "week_1_fundamentals"
        if completed_days > 21:
            current_week = "week_4_data_science"
        elif completed_days > 14:
            current_week = "week_3_data_structures"
        elif completed_days > 7:
            current_week = "week_2_intermediate"
        
        return {
            "completed_days": completed_days,
            "total_days": total_days,
            "completion_rate": completion_rate,
            "current_week": current_week,
            "remaining_days": total_days - completed_days
        }


# Global curriculum agent instance
curriculum_agent = CurriculumAgent()


__all__ = ['CurriculumAgent', 'curriculum_agent']


