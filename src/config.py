"""
Configuration management for Python Tutor AI Agent.
Loads settings from environment variables with fallback defaults.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator, ConfigDict

# Load environment variables from .env file
load_dotenv()

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    google_api_key: str = Field(..., env='GOOGLE_API_KEY')
    
    # Optional API Keys (for future features)
    openai_api_key: Optional[str] = Field(default=None, env='OPENAI_API_KEY')
    anthropic_api_key: Optional[str] = Field(default=None, env='ANTHROPIC_API_KEY')
    huggingface_api_key: Optional[str] = Field(default=None, env='HUGGINGFACE_API_KEY')
    testsrite_mcp_api_key: Optional[str] = Field(default=None, env='TESTSRITE_MCP_API_KEY')
    
    # Application Settings
    app_name: str = Field(default="Python_Tutor_AI", env='APP_NAME')
    app_version: str = Field(default="1.0.0", env='APP_VERSION')
    debug_mode: bool = Field(default=False, env='DEBUG_MODE')
    
    # Database Configuration
    database_url: str = Field(
        default=f"sqlite:///{PROJECT_ROOT}/data/tutor.db",
        env='DATABASE_URL'
    )
    
    # Session Configuration
    session_timeout_minutes: int = Field(default=60, env='SESSION_TIMEOUT_MINUTES')
    auto_save_interval_seconds: int = Field(default=120, env='AUTO_SAVE_INTERVAL_SECONDS')
    
    # Code Execution Sandbox
    code_timeout_seconds: int = Field(default=5, env='CODE_TIMEOUT_SECONDS')
    code_memory_limit_mb: int = Field(default=100, env='CODE_MEMORY_LIMIT_MB')
    
    # Allowed Python imports for code execution
    allowed_imports: list[str] = [
        'math', 'random', 'datetime', 'collections',
        'itertools', 'json', 'statistics', 're',
        'decimal', 'fractions', 'copy', 'functools'
    ]
    
    # Forbidden imports (security)
    forbidden_imports: list[str] = [
        'os', 'sys', 'subprocess', 'eval', 'exec',
        '__import__', 'open', 'file', 'input',
        'compile', 'globals', 'locals', 'socket',
        'urllib', 'requests', 'http'
    ]
    
    # Logging
    log_level: str = Field(default="INFO", env='LOG_LEVEL')
    log_file: str = Field(default="logs/tutor.log", env='LOG_FILE')
    
    # Gradio Configuration
    gradio_server_name: str = Field(default="0.0.0.0", env='GRADIO_SERVER_NAME')
    gradio_server_port: int = Field(default=7860, env='GRADIO_SERVER_PORT')
    gradio_share: bool = Field(default=False, env='GRADIO_SHARE')
    
    # CrewAI Configuration
    crewai_verbose: bool = Field(default=True, env='CREWAI_VERBOSE')
    crewai_process: str = Field(default="sequential", env='CREWAI_PROCESS')
    
    # LLM Configuration
    llm_model: str = Field(default="gemini-2.0-flash-exp", env='LLM_MODEL')
    llm_temperature: float = Field(default=0.7, env='LLM_TEMPERATURE')
    llm_max_tokens: int = Field(default=2048, env='LLM_MAX_TOKENS')
    llm_top_p: float = Field(default=0.95, env='LLM_TOP_P')
    
    # Optional: Vector Database Configuration
    faiss_index_path: Optional[str] = Field(default=None, env='FAISS_INDEX_PATH')
    chromadb_path: Optional[str] = Field(default=None, env='CHROMADB_PATH')
    
    # Optional: Redis Configuration (for distributed sessions)
    redis_host: Optional[str] = Field(default=None, env='REDIS_HOST')
    redis_port: Optional[int] = Field(default=None, env='REDIS_PORT')
    redis_db: Optional[int] = Field(default=None, env='REDIS_DB')
    
    # Optional: External Services
    email_service_api_key: Optional[str] = Field(default=None, env='EMAIL_SERVICE_API_KEY')
    analytics_api_key: Optional[str] = Field(default=None, env='ANALYTICS_API_KEY')
    monitoring_api_key: Optional[str] = Field(default=None, env='MONITORING_API_KEY')
    
    # Paths
    data_dir: Path = PROJECT_ROOT / "data"
    logs_dir: Path = PROJECT_ROOT / "logs"
    curriculum_file: Path = PROJECT_ROOT / "data" / "curriculum" / "topics.json"
    
    @field_validator('google_api_key')
    @classmethod
    def validate_api_key(cls, v):
        if not v or v == "your_google_gemini_api_key_here":
            raise ValueError(
                "GOOGLE_API_KEY not set! "
                "Please set it in .env file or environment variables. "
                "Get your API key from: https://makersuite.google.com/app/apikey"
            )
        return v
    
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=False
    )
        
    def ensure_directories(self):
        """Create necessary directories if they don't exist."""
        directories = [
            self.data_dir,
            self.logs_dir,
            self.data_dir / "sessions",
            self.data_dir / "curriculum",
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def get_database_path(self) -> Path:
        """Get the absolute path to the database file."""
        if self.database_url.startswith('sqlite:///'):
            db_path = self.database_url.replace('sqlite:///', '')
            return Path(db_path).absolute()
        return self.data_dir / "tutor.db"


# Create global settings instance
try:
    settings = Settings()
    settings.ensure_directories()
except ValueError as e:
    print(f"\n❌ Configuration Error: {e}\n")
    print("📝 Setup Instructions:")
    print("1. Copy .env.example to .env")
    print("2. Add your Google Gemini API key to .env")
    print("3. Get API key from: https://makersuite.google.com/app/apikey\n")
    raise


# Export settings
__all__ = ['settings', 'Settings', 'PROJECT_ROOT']

