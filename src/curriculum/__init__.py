"""
Curriculum package for 30-day Python learning plan.
"""

from .thirty_day_plan import (
    get_curriculum,
    get_day_lesson,
    get_next_lesson,
    get_lesson_by_topic
)

__all__ = [
    'get_curriculum',
    'get_day_lesson', 
    'get_next_lesson',
    'get_lesson_by_topic'
]
