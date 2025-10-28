#!/usr/bin/env python3
"""
Configuration Manager for AI Python Tutor.
Helps manage .env file and validate settings.
"""

import sys
import os
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.utils.env_helper import EnvHelper, print_config, validate_config, create_env_template
from src.utils.logger import setup_logger

logger = setup_logger('config_manager', 'logs/config.log')


def main():
    """Main configuration manager function."""
    print("\n" + "="*60)
    print("🔧 AI Python Tutor - Configuration Manager")
    print("="*60)
    
    if len(sys.argv) < 2:
        print_help()
        return
    
    command = sys.argv[1].lower()
    
    if command == "show":
        show_config()
    elif command == "validate":
        validate_configuration()
    elif command == "template":
        create_template()
    elif command == "check":
        check_env_file()
    elif command == "help":
        print_help()
    else:
        print(f"❌ Unknown command: {command}")
        print_help()


def show_config():
    """Show current configuration."""
    print("\n📋 Current Configuration:")
    print_config()


def validate_configuration():
    """Validate current configuration."""
    print("\n🔍 Validating Configuration...")
    
    if validate_config():
        print("\n✅ Configuration is valid and ready to use!")
        return True
    else:
        print("\n❌ Configuration validation failed!")
        print("\n💡 To fix this:")
        print("1. Check your .env file exists")
        print("2. Ensure GOOGLE_API_KEY is set")
        print("3. Run: python scripts/config_manager.py template")
        return False


def create_template():
    """Create .env template file."""
    print("\n📝 Creating .env template...")
    
    template_file = create_env_template()
    if template_file:
        print(f"✅ Template created: {template_file}")
        print("\n📋 Next steps:")
        print("1. Copy .env.template to .env")
        print("2. Edit .env with your actual values")
        print("3. Run: python scripts/config_manager.py validate")
    else:
        print("❌ Failed to create template")


def check_env_file():
    """Check if .env file exists and is readable."""
    print("\n🔍 Checking .env file...")
    
    if EnvHelper.check_env_file():
        print("✅ .env file found and readable")
        
        # Try to load settings
        try:
            from src.config import settings
            print(f"✅ Settings loaded successfully")
            print(f"📊 Google API Key: {'Set' if settings.google_api_key else 'Not set'}")
        except Exception as e:
            print(f"❌ Error loading settings: {e}")
    else:
        print("❌ .env file not found or not readable")
        print("\n💡 To fix this:")
        print("1. Run: python scripts/config_manager.py template")
        print("2. Copy .env.template to .env")
        print("3. Edit .env with your values")


def print_help():
    """Print help information."""
    print("""
🔧 Configuration Manager Commands:

  show      - Show current configuration
  validate  - Validate current configuration
  template  - Create .env template file
  check     - Check .env file status
  help      - Show this help message

Examples:
  python scripts/config_manager.py show
  python scripts/config_manager.py validate
  python scripts/config_manager.py template

Quick Setup:
  1. python scripts/config_manager.py template
  2. cp .env.template .env
  3. Edit .env with your Google API key
  4. python scripts/config_manager.py validate
  5. python src/main.py
""")


if __name__ == "__main__":
    main()

