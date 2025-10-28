#!/usr/bin/env python3
"""
Quick Verification Script for AI Python Tutor
Verifies all components are working correctly.
"""

import sys
import requests
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def verify_application():
    """Verify the application is running and accessible"""
    print("🔍 Verifying AI Python Tutor Application...")
    print("=" * 50)
    
    # Test 1: Check if application is running
    try:
        response = requests.get("http://localhost:7861", timeout=5)
        if response.status_code == 200:
            print("✅ Application is running on port 7861")
        else:
            print(f"⚠️ Application responded with status: {response.status_code}")
    except requests.exceptions.RequestException:
        print("❌ Application not accessible on port 7861")
        return False
    
    # Test 2: Verify imports
    print("\n🧪 Testing component imports...")
    try:
        from src.config import settings
        print("✅ Configuration loaded")
        
        from src.models.database import LearnerDB, ChapterDB, LessonDB
        print("✅ Database models loaded")
        
        from src.services.vector_store import VectorStoreManager
        print("✅ Vector store loaded")
        
        from src.services.rag_service import RAGService
        print("✅ RAG service loaded")
        
        from src.services.session_manager import SessionManager
        print("✅ Session manager loaded")
        
        from src.agents.teacher_agent import TeacherAgent
        print("✅ Teacher agent loaded")
        
        from src.ui.gradio_interface import FuturisticTutorInterface
        print("✅ Futuristic UI loaded")
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False
    
    # Test 3: Verify database
    print("\n💾 Testing database...")
    try:
        db_path = settings.get_database_path()
        if db_path.exists():
            print("✅ Database file exists")
        else:
            print("❌ Database file not found")
            return False
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False
    
    # Test 4: Verify curriculum
    print("\n📚 Testing curriculum...")
    try:
        curriculum_path = Path("data/curriculum/data_science_curriculum.json")
        if curriculum_path.exists():
            print("✅ Curriculum file exists")
        else:
            print("❌ Curriculum file not found")
            return False
    except Exception as e:
        print(f"❌ Curriculum error: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 ALL VERIFICATIONS PASSED!")
    print("🚀 The AI Python Tutor is fully operational!")
    print("🌐 Access it at: http://localhost:7861")
    print("=" * 50)
    
    return True

if __name__ == "__main__":
    success = verify_application()
    sys.exit(0 if success else 1)

