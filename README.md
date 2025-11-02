# 🧠 Multi-Agent AI-Powered Python Tutor

An intelligent, adaptive learning platform that provides personalized Python programming education through **multi-agent AI orchestration**. Learn Python with interactive lessons, real-time code evaluation, and context-aware teaching powered by **CrewAI**, **Google Gemini Flash**, and **RAG (Retrieval Augmented Generation)**.

## 🎯 Overview

Unlike static learning platforms, this AI tutor:
- ✨ **Designs lessons dynamically** based on your skill level
- 📊 **Tracks your progress** automatically and adapts difficulty
- 💻 **Evaluates your code** in real-time with constructive feedback
- 🔄 **Resumes where you left off** with persistent session memory
- 💬 **Answers questions** conversationally anytime during learning

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd Python_Tutor_AI_Agent
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

5. **Initialize database:**
```bash
python scripts/setup_db.py
```

6. **Run the application:**
```bash
python src/main.py
```

The Gradio interface will open at `http://localhost:7860`

## 📁 Project Structure

```
Python_Tutor_AI_Agent/
├── docs/                      # Documentation
│   ├── BRD.md                # Business Requirements
│   └── SDD.md                # System Design
├── src/
│   ├── main.py               # Gradio app entry point
│   ├── config.py             # Configuration
│   ├── agents/               # CrewAI agents
│   ├── models/               # Data models
│   ├── services/             # Business logic
│   ├── database/             # Database layer
│   ├── ui/                   # Gradio interface
│   └── utils/                # Utilities
├── data/                      # Database & session data
├── tests/                     # Unit & integration tests
└── scripts/                   # Setup & utility scripts
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **UI Framework** | Gradio 4.19+ |
| **AI Engine** | Google Gemini Flash 2.0 |
| **Agent Framework** | CrewAI 0.11+ |
| **Database** | SQLite + SQLAlchemy |
| **Language** | Python 3.10+ |

## 📚 Features

### ✅ Phase 1 (MVP) - Available Now
- Multi-agent teaching system with CrewAI
- Dynamic lesson generation using Gemini Flash
- Real-time code evaluation in sandbox
- Progress tracking with SQLite
- Chat-based Gradio interface

### 🚧 Phase 2 (In Progress)
- Adaptive difficulty adjustment
- Enhanced code quality analysis
- Progress dashboard visualization
- Session resume functionality

### 📋 Phase 3 (Planned)
- Data Science curriculum (NumPy, Pandas, Matplotlib)
- Mini-projects and real-world exercises
- Spaced repetition for weak topics

### 🔮 Future Enhancements
- Voice mode (speech-to-text + TTS)
- Gamification (XP, levels, streaks)
- Multi-user support with authentication
- Jupyter notebook integration

## 🧩 How It Works

### Teaching Cycle

```
1. Initialize Session → Assess skill level
2. Generate Lesson → AI creates personalized content
3. Present Exercise → Practice coding challenge
4. Evaluate Code → Run & analyze submission
5. Provide Feedback → Constructive suggestions
6. Update Progress → Track mastery & adapt
7. Repeat → Move to next topic or review
```

### Multi-Agent System

- **Teacher Agent**: Creates lessons and explanations
- **Evaluator Agent**: Grades code and provides feedback
- **Curriculum Agent**: Plans learning path
- **Memory Agent**: Maintains context and progress
- **Question Handler**: Answers learner queries

## 📖 Usage Examples

### Starting Your First Lesson

```python
# Launch the app
python src/main.py

# In the Gradio interface:
1. Select your skill level (Beginner/Intermediate/Advanced)
2. Set your learning goal (e.g., "Data Science")
3. Start learning!
```

### Example Interaction

**AI Tutor:** "Let's learn about Python lists! A list is a collection of items..."

**You:** "Can you show me an example?"

**AI Tutor:** "Sure! Here's a practical example: [code example]"

**AI Tutor:** "Now try this: Create a list of 5 fruits and print each one."

**You:** [Submit your code]

**AI Tutor:** "✅ Great job! You correctly used a for loop. Let's learn about list methods next..."

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_agents.py

# Run with coverage
pytest --cov=src tests/
```

## 🔒 Security

- **Code Sandbox**: Executes learner code in isolated subprocess
- **Import Restrictions**: Blocks dangerous modules (os, sys, subprocess)
- **Resource Limits**: 5-second timeout, 100MB memory cap
- **API Key Protection**: Never commit .env files

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Submit a pull request

## 📊 Performance Targets

| Metric | Target | Status |
|--------|--------|--------|
| Lesson generation | < 3s | ✅ |
| Code evaluation | < 2s | ✅ |
| Database queries | < 100ms | ✅ |
| Session save | < 50ms | ✅ |

## 📝 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- **Google Gemini** for powerful LLM capabilities
- **CrewAI** for multi-agent orchestration
- **Gradio** for beautiful, easy-to-use interfaces

## 📧 Contact

For questions, issues, or suggestions:
- Open an issue on GitHub
- Email: [your-email@example.com]

## 🗺️ Roadmap

- [x] Phase 1: MVP with basic teaching loop
- [x] Phase 2: Adaptive difficulty & evaluation
- [ ] Phase 3: Data Science curriculum
- [ ] Phase 4: Progress persistence
- [ ] Phase 5: Gamification & voice mode

---

**Built with ❤️ for aspiring Python developers**

*Star ⭐ this repo if you find it helpful!*


