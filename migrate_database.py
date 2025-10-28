#!/usr/bin/env python3
"""
Database Migration Script for AI Python Tutor
Adds new columns to existing database schema for vector database integration.
"""

import sys
from pathlib import Path
import sqlite3
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def migrate_database():
    """Migrate existing database to new schema"""
    db_path = settings.get_database_path()
    
    if not db_path.exists():
        logger.info("No existing database found, will be created on first run")
        return True
    
    logger.info(f"Migrating database: {db_path}")
    
    try:
        # Connect to existing database
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Get current table schema
        cursor.execute("PRAGMA table_info(learners)")
        existing_columns = [row[1] for row in cursor.fetchall()]
        
        logger.info(f"Existing learner columns: {existing_columns}")
        
        # Add new columns to learners table if they don't exist
        new_columns = [
            ("last_lesson_id", "VARCHAR(50)"),
            ("total_lessons_completed", "INTEGER DEFAULT 0"),
            ("current_chapter_id", "VARCHAR(50)"),
            ("vector_db_namespace", "VARCHAR(100)")
        ]
        
        for column_name, column_type in new_columns:
            if column_name not in existing_columns:
                try:
                    cursor.execute(f"ALTER TABLE learners ADD COLUMN {column_name} {column_type}")
                    logger.info(f"Added column: {column_name}")
                except sqlite3.Error as e:
                    logger.warning(f"Could not add column {column_name}: {e}")
        
        # Create new tables if they don't exist
        create_tables_sql = [
            """
            CREATE TABLE IF NOT EXISTS chapters (
                chapter_id VARCHAR(50) PRIMARY KEY,
                chapter_number INTEGER NOT NULL,
                title VARCHAR(200) NOT NULL,
                description TEXT,
                skill_level VARCHAR(20) NOT NULL,
                category VARCHAR(50),
                prerequisites TEXT,
                total_lessons INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                CHECK (skill_level IN ('beginner', 'intermediate', 'advanced'))
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS lessons (
                lesson_id VARCHAR(50) PRIMARY KEY,
                chapter_id VARCHAR(50),
                lesson_number INTEGER NOT NULL,
                title VARCHAR(200) NOT NULL,
                topic_keywords TEXT,
                duration_minutes INTEGER,
                vector_db_key VARCHAR(100),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (chapter_id) REFERENCES chapters (chapter_id)
            )
            """
        ]
        
        for sql in create_tables_sql:
            try:
                cursor.execute(sql)
                logger.info("Created/verified new table")
            except sqlite3.Error as e:
                logger.warning(f"Could not create table: {e}")
        
        # Update progress table if needed
        cursor.execute("PRAGMA table_info(progress)")
        progress_columns = [row[1] for row in cursor.fetchall()]
        
        progress_new_columns = [
            ("chapter_id", "VARCHAR(50)"),
            ("lesson_id", "VARCHAR(50)"),
            ("completion_percentage", "INTEGER DEFAULT 0"),
            ("last_accessed", "DATETIME DEFAULT CURRENT_TIMESTAMP")
        ]
        
        for column_name, column_type in progress_new_columns:
            if column_name not in progress_columns:
                try:
                    cursor.execute(f"ALTER TABLE progress ADD COLUMN {column_name} {column_type}")
                    logger.info(f"Added progress column: {column_name}")
                except sqlite3.Error as e:
                    logger.warning(f"Could not add progress column {column_name}: {e}")
        
        # Update code_submissions table if needed
        cursor.execute("PRAGMA table_info(code_submissions)")
        submission_columns = [row[1] for row in cursor.fetchall()]
        
        submission_new_columns = [
            ("lesson_id", "VARCHAR(50)"),
            ("vector_db_key", "VARCHAR(100)")
        ]
        
        for column_name, column_type in submission_new_columns:
            if column_name not in submission_columns:
                try:
                    cursor.execute(f"ALTER TABLE code_submissions ADD COLUMN {column_name} {column_type}")
                    logger.info(f"Added submission column: {column_name}")
                except sqlite3.Error as e:
                    logger.warning(f"Could not add submission column {column_name}: {e}")
        
        # Commit changes
        conn.commit()
        logger.info("Database migration completed successfully")
        
        return True
        
    except Exception as e:
        logger.error(f"Database migration failed: {e}")
        return False
    finally:
        conn.close()


def populate_curriculum():
    """Populate database with curriculum data"""
    db_path = settings.get_database_path()
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Load curriculum data
        curriculum_path = Path("data/curriculum/data_science_curriculum.json")
        if not curriculum_path.exists():
            logger.warning("Curriculum file not found, skipping population")
            return True
        
        import json
        with open(curriculum_path, 'r') as f:
            curriculum = json.load(f)
        
        # Insert chapters and lessons
        for skill_level, chapters in curriculum.items():
            for chapter_data in chapters:
                # Insert chapter
                cursor.execute("""
                    INSERT OR REPLACE INTO chapters 
                    (chapter_id, chapter_number, title, description, skill_level, category, prerequisites, total_lessons)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    chapter_data["chapter_id"],
                    chapter_data["chapter_number"],
                    chapter_data["title"],
                    chapter_data.get("description", ""),
                    chapter_data["skill_level"],
                    chapter_data.get("category", ""),
                    json.dumps(chapter_data.get("prerequisites", [])),
                    len(chapter_data["lessons"])
                ))
                
                # Insert lessons
                for lesson_data in chapter_data["lessons"]:
                    cursor.execute("""
                        INSERT OR REPLACE INTO lessons 
                        (lesson_id, chapter_id, lesson_number, title, topic_keywords, duration_minutes)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        lesson_data["lesson_id"],
                        chapter_data["chapter_id"],
                        lesson_data["lesson_number"],
                        lesson_data["title"],
                        json.dumps(lesson_data.get("topic_keywords", [])),
                        lesson_data.get("duration_minutes", 30)
                    ))
        
        conn.commit()
        logger.info("Curriculum data populated successfully")
        
        return True
        
    except Exception as e:
        logger.error(f"Curriculum population failed: {e}")
        return False
    finally:
        conn.close()


def main():
    """Run database migration"""
    print("🔄 Starting Database Migration")
    print("=" * 50)
    
    # Migrate database schema
    if migrate_database():
        print("✅ Database schema migration completed")
    else:
        print("❌ Database schema migration failed")
        return False
    
    # Populate curriculum data
    if populate_curriculum():
        print("✅ Curriculum data populated")
    else:
        print("❌ Curriculum data population failed")
        return False
    
    print("\n🎉 Database migration completed successfully!")
    print("The application is now ready to run with the new schema.")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

