"""
Environment configuration helper.
Provides utilities for managing and validating environment variables.
"""

import os
from typing import Dict, Any, Optional
from pathlib import Path

from src.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class EnvHelper:
    """Helper class for environment variable management."""
    
    @staticmethod
    def get_all_settings() -> Dict[str, Any]:
        """Get all current settings as a dictionary."""
        return {
            # API Keys
            'google_api_key': settings.google_api_key[:10] + '...' if settings.google_api_key else None,
            'openai_api_key': settings.openai_api_key[:10] + '...' if settings.openai_api_key else None,
            'anthropic_api_key': settings.anthropic_api_key[:10] + '...' if settings.anthropic_api_key else None,
            'huggingface_api_key': settings.huggingface_api_key[:10] + '...' if settings.huggingface_api_key else None,
            
            # Application
            'app_name': settings.app_name,
            'app_version': settings.app_version,
            'debug_mode': settings.debug_mode,
            
            # Database
            'database_url': settings.database_url,
            
            # Session
            'session_timeout_minutes': settings.session_timeout_minutes,
            'auto_save_interval_seconds': settings.auto_save_interval_seconds,
            
            # Code Execution
            'code_timeout_seconds': settings.code_timeout_seconds,
            'code_memory_limit_mb': settings.code_memory_limit_mb,
            
            # Logging
            'log_level': settings.log_level,
            'log_file': settings.log_file,
            
            # Gradio
            'gradio_server_name': settings.gradio_server_name,
            'gradio_server_port': settings.gradio_server_port,
            'gradio_share': settings.gradio_share,
            
            # CrewAI
            'crewai_verbose': settings.crewai_verbose,
            'crewai_process': settings.crewai_process,
            
            # LLM
            'llm_model': settings.llm_model,
            'llm_temperature': settings.llm_temperature,
            'llm_max_tokens': settings.llm_max_tokens,
            'llm_top_p': settings.llm_top_p,
            
            # Optional Services
            'faiss_index_path': settings.faiss_index_path,
            'chromadb_path': settings.chromadb_path,
            'redis_host': settings.redis_host,
            'redis_port': settings.redis_port,
            'redis_db': settings.redis_db,
            'email_service_api_key': settings.email_service_api_key[:10] + '...' if settings.email_service_api_key else None,
            'analytics_api_key': settings.analytics_api_key[:10] + '...' if settings.analytics_api_key else None,
            'monitoring_api_key': settings.monitoring_api_key[:10] + '...' if settings.monitoring_api_key else None,
        }
    
    @staticmethod
    def validate_required_settings() -> Dict[str, bool]:
        """Validate that all required settings are properly configured."""
        validation = {
            'google_api_key': bool(settings.google_api_key and settings.google_api_key != "your_google_gemini_api_key_here"),
            'database_url': bool(settings.database_url),
            'app_name': bool(settings.app_name),
            'app_version': bool(settings.app_version),
        }
        
        return validation
    
    @staticmethod
    def get_missing_settings() -> list[str]:
        """Get list of missing or invalid required settings."""
        validation = EnvHelper.validate_required_settings()
        missing = [key for key, valid in validation.items() if not valid]
        return missing
    
    @staticmethod
    def print_settings_summary():
        """Print a summary of current settings."""
        print("\n" + "="*60)
        print("🔧 CURRENT CONFIGURATION")
        print("="*60)
        
        settings_dict = EnvHelper.get_all_settings()
        
        # Required settings
        print("\n📋 REQUIRED SETTINGS:")
        required = ['google_api_key', 'database_url', 'app_name', 'app_version']
        for key in required:
            value = settings_dict.get(key, 'NOT SET')
            status = "✅" if value and value != "NOT SET" else "❌"
            print(f"  {status} {key.upper()}: {value}")
        
        # API Keys
        print("\n🔑 API KEYS:")
        api_keys = ['google_api_key', 'openai_api_key', 'anthropic_api_key', 'huggingface_api_key']
        for key in api_keys:
            value = settings_dict.get(key)
            status = "✅" if value else "⚪"
            print(f"  {status} {key.upper()}: {'Set' if value else 'Not set'}")
        
        # Application settings
        print("\n⚙️  APPLICATION:")
        app_settings = ['app_name', 'app_version', 'debug_mode', 'log_level']
        for key in app_settings:
            value = settings_dict.get(key)
            print(f"  📝 {key.upper()}: {value}")
        
        # Server settings
        print("\n🌐 SERVER:")
        server_settings = ['gradio_server_name', 'gradio_server_port', 'gradio_share']
        for key in server_settings:
            value = settings_dict.get(key)
            print(f"  🌐 {key.upper()}: {value}")
        
        # LLM settings
        print("\n🤖 LLM CONFIGURATION:")
        llm_settings = ['llm_model', 'llm_temperature', 'llm_max_tokens', 'llm_top_p']
        for key in llm_settings:
            value = settings_dict.get(key)
            print(f"  🧠 {key.upper()}: {value}")
        
        # Code execution
        print("\n💻 CODE EXECUTION:")
        code_settings = ['code_timeout_seconds', 'code_memory_limit_mb']
        for key in code_settings:
            value = settings_dict.get(key)
            print(f"  ⚡ {key.upper()}: {value}")
        
        # Validation
        missing = EnvHelper.get_missing_settings()
        if missing:
            print(f"\n❌ MISSING REQUIRED SETTINGS: {', '.join(missing)}")
            print("💡 Please update your .env file with the required values.")
        else:
            print("\n✅ All required settings are configured!")
        
        print("="*60)
    
    @staticmethod
    def create_env_template(output_file: str = ".env.template") -> str:
        """Create a template .env file with all available settings."""
        template_content = """# AI Python Tutor - Environment Configuration Template
# Copy this file to .env and update the values as needed

# =============================================================================
# REQUIRED SETTINGS (Must be configured)
# =============================================================================

# Google Gemini API Key (REQUIRED)
# Get your free API key from: https://makersuite.google.com/app/apikey
GOOGLE_API_KEY=your_google_gemini_api_key_here

# =============================================================================
# APPLICATION SETTINGS
# =============================================================================

APP_NAME=Python_Tutor_AI
APP_VERSION=1.0.0
DEBUG_MODE=False

# =============================================================================
# DATABASE CONFIGURATION
# =============================================================================

DATABASE_URL=sqlite:///./data/tutor.db

# =============================================================================
# SESSION CONFIGURATION
# =============================================================================

SESSION_TIMEOUT_MINUTES=60
AUTO_SAVE_INTERVAL_SECONDS=120

# =============================================================================
# CODE EXECUTION SANDBOX
# =============================================================================

CODE_TIMEOUT_SECONDS=5
CODE_MEMORY_LIMIT_MB=100

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

LOG_LEVEL=INFO
LOG_FILE=logs/tutor.log

# =============================================================================
# GRADIO WEB INTERFACE
# =============================================================================

GRADIO_SERVER_NAME=0.0.0.0
GRADIO_SERVER_PORT=7860
GRADIO_SHARE=False

# =============================================================================
# CREWAI AGENT FRAMEWORK
# =============================================================================

CREWAI_VERBOSE=True
CREWAI_PROCESS=sequential

# =============================================================================
# LLM CONFIGURATION (Google Gemini)
# =============================================================================

LLM_MODEL=gemini-2.0-flash-exp
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2048
LLM_TOP_P=0.95

# =============================================================================
# OPTIONAL: ADDITIONAL API KEYS (for future features)
# =============================================================================

# OpenAI API Key (for future OpenAI integration)
# OPENAI_API_KEY=your_openai_key_here

# Anthropic API Key (for future Claude integration)
# ANTHROPIC_API_KEY=your_anthropic_key_here

# Hugging Face API Key (for future model hosting)
# HUGGINGFACE_API_KEY=your_huggingface_key_here

# =============================================================================
# OPTIONAL: VECTOR DATABASE (for future semantic search)
# =============================================================================

# FAISS Index Path (for local vector storage)
# FAISS_INDEX_PATH=./data/faiss_index

# ChromaDB Path (for vector database)
# CHROMADB_PATH=./data/chromadb

# =============================================================================
# OPTIONAL: REDIS (for distributed sessions)
# =============================================================================

# REDIS_HOST=localhost
# REDIS_PORT=6379
# REDIS_DB=0

# =============================================================================
# OPTIONAL: EXTERNAL SERVICES
# =============================================================================

# Email Service API Key (for notifications)
# EMAIL_SERVICE_API_KEY=your_email_service_key

# Analytics API Key (for usage tracking)
# ANALYTICS_API_KEY=your_analytics_key

# Monitoring API Key (for system monitoring)
# MONITORING_API_KEY=your_monitoring_key

# =============================================================================
# NOTES
# =============================================================================

# 1. Only GOOGLE_API_KEY is required to run the application
# 2. All other settings have sensible defaults
# 3. Uncomment optional settings only if you need them
# 4. Never commit .env files to version control
# 5. Use .env.example as a template for team members
"""
        
        try:
            with open(output_file, 'w') as f:
                f.write(template_content)
            logger.info(f"Created environment template: {output_file}")
            return output_file
        except Exception as e:
            logger.error(f"Error creating template: {e}")
            return ""
    
    @staticmethod
    def check_env_file() -> bool:
        """Check if .env file exists and is readable."""
        env_file = Path(".env")
        if not env_file.exists():
            logger.warning(".env file not found")
            return False
        
        try:
            with open(env_file, 'r') as f:
                content = f.read()
            logger.info(".env file found and readable")
            return True
        except Exception as e:
            logger.error(f"Error reading .env file: {e}")
            return False


# Convenience functions
def print_config():
    """Print current configuration summary."""
    EnvHelper.print_settings_summary()


def validate_config():
    """Validate configuration and return True if valid."""
    missing = EnvHelper.get_missing_settings()
    if missing:
        print(f"❌ Configuration invalid. Missing: {', '.join(missing)}")
        return False
    print("✅ Configuration is valid!")
    return True


def create_env_template():
    """Create .env template file."""
    return EnvHelper.create_env_template()


__all__ = [
    'EnvHelper',
    'print_config',
    'validate_config',
    'create_env_template'
]

