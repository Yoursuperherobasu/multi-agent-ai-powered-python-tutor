"""
Database setup script.
Initializes database tables and seeds with curriculum data.
"""

import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import settings
from src.models.database import init_database, get_db_session
from src.models.database import TopicDB
from src.utils.logger import setup_logger
import json

logger = setup_logger('setup_db', 'logs/setup.log')


def create_tables():
    """Create all database tables."""
    logger.info("Creating database tables...")
    try:
        engine = init_database()
        logger.info("✅ Database tables created successfully")
        return engine
    except Exception as e:
        logger.error(f"❌ Error creating tables: {e}", exc_info=True)
        raise


def seed_curriculum():
    """Seed database with curriculum topics."""
    logger.info("Seeding curriculum data...")
    
    curriculum_file = settings.curriculum_file
    
    # Load curriculum from JSON
    if not curriculum_file.exists():
        logger.warning(f"Curriculum file not found: {curriculum_file}")
        logger.info("Using default curriculum...")
        topics_data = get_default_curriculum()
    else:
        with open(curriculum_file, 'r') as f:
            topics_data = json.load(f)
    
    db = get_db_session()
    try:
        topics_added = 0
        
        for level, categories in topics_data.items():
            for category, topics in categories.items():
                for topic_data in topics:
                    # Check if topic already exists
                    existing = db.query(TopicDB).filter_by(topic_id=topic_data['id']).first()
                    
                    if not existing:
                        topic = TopicDB(
                            topic_id=topic_data['id'],
                            topic_name=topic_data['name'],
                            category=category,
                            difficulty_level=topic_data.get('difficulty', 5),
                            prerequisites=json.dumps(topic_data.get('prereqs', [])),
                            description=topic_data.get('description', ''),
                            estimated_duration_minutes=topic_data.get('duration', 30),
                            example_code=topic_data.get('example', ''),
                            learning_objectives=json.dumps(topic_data.get('objectives', []))
                        )
                        db.add(topic)
                        topics_added += 1
                        logger.info(f"Added topic: {topic_data['name']}")
        
        db.commit()
        logger.info(f"✅ Seeded {topics_added} topics successfully")
    
    except Exception as e:
        logger.error(f"❌ Error seeding curriculum: {e}", exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()


def get_default_curriculum():
    """Get default curriculum structure."""
    return {
        "beginner": {
            "basics": [
                {
                    "id": "variables",
                    "name": "Variables and Data Types",
                    "difficulty": 1,
                    "prereqs": [],
                    "description": "Learn about variables, integers, floats, strings, and booleans",
                    "duration": 20
                },
                {
                    "id": "operators",
                    "name": "Operators",
                    "difficulty": 2,
                    "prereqs": ["variables"],
                    "description": "Arithmetic, comparison, and logical operators",
                    "duration": 25
                },
                {
                    "id": "conditionals",
                    "name": "If-Else Statements",
                    "difficulty": 3,
                    "prereqs": ["operators"],
                    "description": "Conditional logic and branching",
                    "duration": 30
                },
                {
                    "id": "loops",
                    "name": "For and While Loops",
                    "difficulty": 4,
                    "prereqs": ["conditionals"],
                    "description": "Iteration and loops",
                    "duration": 35
                },
                {
                    "id": "lists",
                    "name": "Lists",
                    "difficulty": 4,
                    "prereqs": ["loops"],
                    "description": "Working with lists and list operations",
                    "duration": 30
                },
                {
                    "id": "strings",
                    "name": "String Operations",
                    "difficulty": 3,
                    "prereqs": ["variables"],
                    "description": "String methods and manipulation",
                    "duration": 25
                },
                {
                    "id": "functions",
                    "name": "Functions",
                    "difficulty": 5,
                    "prereqs": ["lists"],
                    "description": "Defining and calling functions",
                    "duration": 40
                },
                {
                    "id": "dictionaries",
                    "name": "Dictionaries",
                    "difficulty": 5,
                    "prereqs": ["lists"],
                    "description": "Working with key-value pairs",
                    "duration": 35
                }
            ]
        },
        "intermediate": {
            "advanced_concepts": [
                {
                    "id": "list_comp",
                    "name": "List Comprehensions",
                    "difficulty": 6,
                    "prereqs": ["lists", "loops"],
                    "description": "Concise list creation and filtering",
                    "duration": 30
                },
                {
                    "id": "lambda",
                    "name": "Lambda Functions",
                    "difficulty": 6,
                    "prereqs": ["functions"],
                    "description": "Anonymous functions and functional programming",
                    "duration": 25
                },
                {
                    "id": "file_io",
                    "name": "File Handling",
                    "difficulty": 5,
                    "prereqs": ["strings"],
                    "description": "Reading and writing files",
                    "duration": 35
                },
                {
                    "id": "exceptions",
                    "name": "Exception Handling",
                    "difficulty": 6,
                    "prereqs": ["functions"],
                    "description": "Try-except blocks and error handling",
                    "duration": 30
                },
                {
                    "id": "oop_basics",
                    "name": "Classes and Objects",
                    "difficulty": 7,
                    "prereqs": ["functions", "dictionaries"],
                    "description": "Object-oriented programming basics",
                    "duration": 45
                }
            ]
        },
        "advanced": {
            "data_science": [
                {
                    "id": "numpy_intro",
                    "name": "NumPy Basics",
                    "difficulty": 7,
                    "prereqs": ["lists"],
                    "description": "Introduction to NumPy arrays and operations",
                    "duration": 40
                },
                {
                    "id": "pandas_intro",
                    "name": "Pandas Basics",
                    "difficulty": 8,
                    "prereqs": ["dictionaries", "numpy_intro"],
                    "description": "DataFrames and Series",
                    "duration": 45
                },
                {
                    "id": "matplotlib",
                    "name": "Data Visualization",
                    "difficulty": 7,
                    "prereqs": ["pandas_intro"],
                    "description": "Creating plots with Matplotlib",
                    "duration": 40
                }
            ]
        }
    }


def main():
    """Main setup function."""
    print("\n" + "=" * 60)
    print("🔧 Database Setup")
    print("=" * 60 + "\n")
    
    try:
        # Ensure directories exist
        settings.ensure_directories()
        print("✅ Directories created")
        
        # Create tables
        print("\n📊 Creating database tables...")
        create_tables()
        print("✅ Tables created")
        
        # Seed curriculum
        print("\n📚 Seeding curriculum data...")
        seed_curriculum()
        print("✅ Curriculum seeded")
        
        print("\n" + "=" * 60)
        print("✅ Database setup completed successfully!")
        print("=" * 60)
        print(f"\n💾 Database location: {settings.get_database_path()}")
        print("\n🚀 You can now run: python src/main.py\n")
    
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        print("\n💡 Check logs/setup.log for details")
        sys.exit(1)


if __name__ == "__main__":
    main()


