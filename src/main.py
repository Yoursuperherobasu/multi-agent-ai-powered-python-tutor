"""
Main entry point for the AI Python Tutor application.
Initializes database and launches Gradio interface.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import settings
from src.models.database import init_database
from src.ui.gradio_interface import create_interface
from src.utils.logger import setup_logger
from src.utils.env_helper import print_config, validate_config

# Setup logger
logger = setup_logger(
    'main',
    log_file=settings.log_file,
    level=settings.log_level
)


def main():
    """Main function to run the application."""
    logger.info("=" * 60)
    logger.info("Starting AI Python Tutor Application")
    logger.info("=" * 60)
    
    try:
        # Print configuration summary
        print_config()
        
        # Validate configuration
        if not validate_config():
            print("\n❌ Configuration validation failed!")
            print("💡 Please check your .env file and ensure all required settings are configured.")
            print("📝 Run 'python -c \"from src.utils.env_helper import create_env_template; create_env_template()\"' to create a template.")
            sys.exit(1)
        
        # Ensure directories exist
        settings.ensure_directories()
        logger.info("✅ Directories initialized")
        
        # Initialize database
        logger.info("Initializing database...")
        engine = init_database()
        logger.info("✅ Database initialized")
        
        # Create Gradio interface
        logger.info("Creating Gradio interface...")
        demo = create_interface()
        logger.info("✅ Interface created")
        
        # Launch application
        logger.info(f"Launching application on {settings.gradio_server_name}:{settings.gradio_server_port}")
        logger.info("=" * 60)
        
        # Try to find an available port
        import socket
        def find_free_port(start_port=7860, max_attempts=10):
            for port in range(start_port, start_port + max_attempts):
                try:
                    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                        s.bind(('', port))
                        return port
                except OSError:
                    continue
            return None
        
        # Find available port
        available_port = find_free_port(settings.gradio_server_port)
        if available_port is None:
            logger.error("❌ Could not find any available port")
            raise OSError("No available ports found")
        
        logger.info(f"🌐 Using port: {available_port}")
        
        print("\n" + "=" * 60)
        print("🧠 AI-Powered Python Mentor")
        print("=" * 60)
        print(f"🌐 Server running on: http://{settings.gradio_server_name}:{available_port}")
        print(f"📊 Debug mode: {settings.debug_mode}")
        print(f"💾 Database: {settings.get_database_path()}")
        print(f"🤖 LLM Model: {settings.llm_model}")
        print(f"🌡️  Temperature: {settings.llm_temperature}")
        print("=" * 60)
        print("\n✨ Ready to teach! Open the URL above in your browser.\n")
        
        demo.launch(
            server_name=settings.gradio_server_name,
            server_port=available_port,
            share=settings.gradio_share,
            debug=settings.debug_mode,
            inbrowser=False,  # Don't auto-open browser
            quiet=False,      # Show startup messages
            show_error=True   # Show errors in console
        )
    
    except KeyboardInterrupt:
        logger.info("\n👋 Shutting down gracefully...")
        print("\n👋 Thanks for learning with us!")
    
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}", exc_info=True)
        print(f"\n❌ Error starting application: {e}")
        print("\n💡 Tips:")
        print("1. Check that your GOOGLE_API_KEY is set in .env")
        print("2. Ensure all dependencies are installed: pip install -r requirements.txt")
        print("3. Check logs/tutor.log for detailed error information")
        sys.exit(1)


if __name__ == "__main__":
    main()

