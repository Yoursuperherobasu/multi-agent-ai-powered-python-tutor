# 🔧 Environment Configuration Guide

Complete guide for setting up and managing your `.env` file for the AI Python Tutor.

---

## 📋 Quick Setup (2 minutes)

### 1. Get Your FREE Google API Key

1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key (starts with `AIza...`)

### 2. Configure Your .env File

```bash
# Edit the .env file
nano .env  # macOS/Linux
# OR
notepad .env  # Windows
```

**Change this line:**
```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
```

**To:**
```env
GOOGLE_API_KEY=AIzaSy...your_actual_key_here
```

### 3. Validate Configuration

```bash
python scripts/config_manager.py validate
```

### 4. Run the Application

```bash
python src/main.py
```

---

## 🔧 Configuration Management Tools

### Show Current Settings
```bash
python scripts/config_manager.py show
```

### Validate Configuration
```bash
python scripts/config_manager.py validate
```

### Create Template
```bash
python scripts/config_manager.py template
```

### Check .env File
```bash
python scripts/config_manager.py check
```

---

## 📝 Complete .env Reference

### Required Settings (Must Configure)

```env
# Google Gemini API Key (REQUIRED)
# Get from: https://makersuite.google.com/app/apikey
GOOGLE_API_KEY=AIzaSy...your_actual_key_here
```

### Application Settings

```env
# Application Identity
APP_NAME=Python_Tutor_AI
APP_VERSION=1.0.0
DEBUG_MODE=False

# Database
DATABASE_URL=sqlite:///./data/tutor.db

# Session Management
SESSION_TIMEOUT_MINUTES=60
AUTO_SAVE_INTERVAL_SECONDS=120
```

### Code Execution Settings

```env
# Sandbox Configuration
CODE_TIMEOUT_SECONDS=5
CODE_MEMORY_LIMIT_MB=100
```

### Logging Configuration

```env
# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/tutor.log
```

### Web Interface Settings

```env
# Gradio Server
GRADIO_SERVER_NAME=0.0.0.0
GRADIO_SERVER_PORT=7860
GRADIO_SHARE=False
```

### AI Agent Settings

```env
# CrewAI Configuration
CREWAI_VERBOSE=True
CREWAI_PROCESS=sequential
```

### LLM Configuration

```env
# Google Gemini Settings
LLM_MODEL=gemini-2.0-flash-exp
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2048
LLM_TOP_P=0.95
```

### Optional: Additional API Keys

```env
# For future features
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
HUGGINGFACE_API_KEY=your_huggingface_key_here
```

### Optional: Vector Database

```env
# For semantic search (future)
FAISS_INDEX_PATH=./data/faiss_index
CHROMADB_PATH=./data/chromadb
```

### Optional: Redis (Distributed Sessions)

```env
# For multi-instance deployment
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
```

### Optional: External Services

```env
# For notifications and analytics
EMAIL_SERVICE_API_KEY=your_email_service_key
ANALYTICS_API_KEY=your_analytics_key
MONITORING_API_KEY=your_monitoring_key
```

---

## 🎯 Configuration Examples

### Development Setup
```env
GOOGLE_API_KEY=AIzaSy...your_key
DEBUG_MODE=True
LOG_LEVEL=DEBUG
GRADIO_SERVER_PORT=7860
```

### Production Setup
```env
GOOGLE_API_KEY=AIzaSy...your_key
DEBUG_MODE=False
LOG_LEVEL=INFO
GRADIO_SERVER_PORT=80
```

### Testing Setup
```env
GOOGLE_API_KEY=AIzaSy...your_key
DEBUG_MODE=True
LOG_LEVEL=DEBUG
CODE_TIMEOUT_SECONDS=2
```

---

## 🔍 Troubleshooting

### Error: "GOOGLE_API_KEY not set"

**Solution:**
1. Check .env file exists: `ls -la .env`
2. Verify API key is set: `grep GOOGLE_API_KEY .env`
3. Ensure no extra spaces: `GOOGLE_API_KEY=AIzaSy...` (not `GOOGLE_API_KEY = AIzaSy...`)

### Error: "Configuration validation failed"

**Solution:**
```bash
# Check what's missing
python scripts/config_manager.py validate

# Create fresh template
python scripts/config_manager.py template
cp .env.template .env

# Edit .env with your values
nano .env
```

### Error: "Module not found"

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Error: "Database connection failed"

**Solution:**
```bash
# Check database URL
grep DATABASE_URL .env

# Should be: DATABASE_URL=sqlite:///./data/tutor.db

# Initialize database
python scripts/setup_db.py
```

---

## 🛠️ Advanced Configuration

### Custom Model Settings

```env
# Use different Gemini model
LLM_MODEL=gemini-1.5-pro

# Adjust creativity (0.0 = deterministic, 1.0 = very creative)
LLM_TEMPERATURE=0.5

# Increase response length
LLM_MAX_TOKENS=4096
```

### Custom Server Settings

```env
# Run on different port
GRADIO_SERVER_PORT=8080

# Enable public sharing (creates public URL)
GRADIO_SHARE=True

# Bind to specific interface
GRADIO_SERVER_NAME=127.0.0.1
```

### Custom Code Execution

```env
# Increase timeout for complex code
CODE_TIMEOUT_SECONDS=10

# Increase memory limit
CODE_MEMORY_LIMIT_MB=200
```

### Custom Logging

```env
# More verbose logging
LOG_LEVEL=DEBUG

# Different log file
LOG_FILE=logs/debug.log
```

---

## 🔒 Security Best Practices

### 1. Never Commit .env Files
```bash
# .env is already in .gitignore
git status  # Should not show .env
```

### 2. Use Environment Variables in Production
```bash
# Instead of .env file, use system environment
export GOOGLE_API_KEY=AIzaSy...your_key
export DEBUG_MODE=False
python src/main.py
```

### 3. Rotate API Keys Regularly
- Generate new API key
- Update .env file
- Test application
- Revoke old key

### 4. Use Different Keys for Different Environments
```env
# Development
GOOGLE_API_KEY=AIzaSy...dev_key

# Production
GOOGLE_API_KEY=AIzaSy...prod_key
```

---

## 📊 Configuration Validation

The system automatically validates your configuration on startup:

### Required Settings Check
- ✅ Google API Key is set and valid
- ✅ Database URL is configured
- ✅ Application name and version are set

### Optional Settings Check
- ⚪ Additional API keys (if provided)
- ⚪ External services (if configured)
- ⚪ Vector database paths (if set)

### Validation Commands
```bash
# Quick validation
python scripts/config_manager.py validate

# Detailed configuration view
python scripts/config_manager.py show

# Check .env file status
python scripts/config_manager.py check
```

---

## 🚀 Quick Start Commands

### First Time Setup
```bash
# 1. Get API key from https://makersuite.google.com/app/apikey
# 2. Configure .env
nano .env  # Add your GOOGLE_API_KEY

# 3. Validate
python scripts/config_manager.py validate

# 4. Setup database
python scripts/setup_db.py

# 5. Run
python src/main.py
```

### Daily Usage
```bash
# Just run the application
python src/main.py
```

### Development
```bash
# Enable debug mode
echo "DEBUG_MODE=True" >> .env

# Run with debug logging
python src/main.py
```

---

## 📞 Need Help?

### Check Configuration
```bash
python scripts/config_manager.py show
```

### Validate Settings
```bash
python scripts/config_manager.py validate
```

### Create Fresh Template
```bash
python scripts/config_manager.py template
```

### View Logs
```bash
tail -f logs/tutor.log
```

---

## 🎯 Summary

**Minimum Required:**
1. Set `GOOGLE_API_KEY` in `.env`
2. Run `python scripts/config_manager.py validate`
3. Run `python src/main.py`

**Everything else has sensible defaults!**

---

**Happy Learning! 🎓🐍**

