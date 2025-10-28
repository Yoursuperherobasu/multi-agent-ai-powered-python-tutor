#!/usr/bin/env python3
"""
Database Migration Script
Adds current_learning_day field to learners table for 30-day curriculum support.
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.database import init_database, get_db_session, LearnerDB
from src.utils.logger import get_logger
from sqlalchemy import text

logger = get_logger("migration")


def migrate_add_learning_day():
    """Add current_learning_day field to learners table."""
    logger.info("Starting migration: Add current_learning_day field")
    
    try:
        # Initialize database
        engine = init_database()
        
        # Check if column already exists
        db = get_db_session()
        try:
            # Try to query the column
            db.execute(text("SELECT current_learning_day FROM learners LIMIT 1"))
            logger.info("Column current_learning_day already exists")
            return True
        except Exception:
            # Column doesn't exist, add it
            logger.info("Adding current_learning_day column to learners table")
            
            # Add the column
            db.execute(text("ALTER TABLE learners ADD COLUMN current_learning_day INTEGER DEFAULT 1"))
            db.commit()
            
            # Update existing learners to start at day 1
            db.execute(text("UPDATE learners SET current_learning_day = 1 WHERE current_learning_day IS NULL"))
            db.commit()
            
            logger.info("Successfully added current_learning_day column")
            return True
            
    except Exception as e:
        logger.error(f"Migration failed: {e}", exc_info=True)
        return False
    finally:
        db.close()


def main():
    """Run the migration."""
    logger.info("=" * 50)
    logger.info("Database Migration: Add Learning Day Field")
    logger.info("=" * 50)
    
    success = migrate_add_learning_day()
    
    if success:
        logger.info("✅ Migration completed successfully!")
        logger.info("All learners now have current_learning_day field set to 1")
    else:
        logger.error("❌ Migration failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
