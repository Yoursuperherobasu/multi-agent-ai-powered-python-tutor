# 🚀 Getting Started with AI Python Mentor

## Welcome! 👋

You're about to start learning Python with an AI tutor that adapts to your needs. This guide will get you running in **5 minutes**.

---

## ⚡ Super Quick Start (Recommended)

**On macOS/Linux:**
```bash
cd /Users/basusingh/Desktop/genAI_cursor/Python_Tutor_AI_Agent
./scripts/run.sh
```

**On Windows:**
```bash
cd C:\Users\...\Python_Tutor_AI_Agent
scripts\run.bat
```

The script will:
1. ✅ Create virtual environment (if needed)
2. ✅ Install all dependencies (if needed)
3. ✅ Prompt for API key (if not set)
4. ✅ Initialize database (if needed)
5. ✅ Launch the application

**Then open:** http://localhost:7860 in your browser

---

## 📋 Manual Setup (If You Prefer)

### Step 1: Get Your FREE API Key

1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with Google
3. Click "Create API Key"
4. Copy the key

**Free Tier Includes:**
- 15 requests/minute
- 1,500 requests/day
- Perfect for learning!

### Step 2: Setup Environment

```bash
# Navigate to project
cd /Users/basusingh/Desktop/genAI_cursor/Python_Tutor_AI_Agent

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate          # macOS/Linux
# OR
venv\Scripts\activate             # Windows

# Install dependencies
pip install -r requirements.txt

# Setup environment file
cp .env.example .env

# Edit .env and add your API key
nano .env                          # macOS/Linux
# OR
notepad .env                       # Windows
```

**In the .env file, change this line:**
```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
```
**To:**
```env
GOOGLE_API_KEY=AIzaSy...your_actual_key...
```

### Step 3: Initialize Database

```bash
python scripts/setup_db.py
```

You should see:
```
✅ Directories created
✅ Tables created
✅ Curriculum seeded
✅ Database setup completed successfully!
```

### Step 4: Launch!

```bash
python src/main.py
```

**Open browser:** http://localhost:7860

---

## 🎯 Your First Session

### 1. Start Session

- **Name:** Enter your name (e.g., "Alex")
- **Skill Level:** Choose one:
  - **Beginner** → "I've never coded before"
  - **Intermediate** → "I know some Python basics"
  - **Advanced** → "I'm ready for data science"
- Click **"Start Session"**

### 2. Begin Learning

- Click **"Start New Lesson"**
- Read the lesson content
- Study the code examples
- Note the key points

### 3. Practice Coding

Let's say you're learning about variables:

**Lesson Exercise:** *Create a variable called `age` with your age and print it*

**Your Code:**
```python
age = 25
print(age)
```

- Write code in the **Code Editor** (right panel)
- Click **"Submit Code"**

### 4. Get Feedback

The AI will:
- ✅ Run your code
- ✅ Check correctness
- ✅ Provide feedback
- ✅ Give score (0-100)
- ✅ Suggest improvements

**Example Feedback:**
```
Score: 90/100 ✅

Great work! Your code runs correctly.

Strengths:
- Correct variable assignment
- Proper use of print()

Suggestion:
- Try adding a comment to explain what the variable stores

Next Steps: Ready for the next lesson!
```

### 5. Ask Questions

At any time, type questions like:
- "What is a variable?"
- "Can you explain this error?"
- "Show me another example"

The AI will answer contextually.

### 6. Progress to Next Lesson

When you score **70+**, you're ready for the next topic!

Click **"Start New Lesson"** again.

---

## 💡 Learning Tips

### 1. **Be Consistent**
- **Better:** 30 minutes daily
- **Worse:** 3 hours once a week

### 2. **Type Code Yourself**
- Don't copy-paste
- Muscle memory matters
- You'll remember better

### 3. **Make Mistakes**
- Errors are learning opportunities
- The AI helps you understand why
- Trial and error builds intuition

### 4. **Ask Questions**
- No question is too simple
- Ask "why" not just "how"
- Build deep understanding

### 5. **Practice Beyond Lessons**
- Try variations
- Experiment with examples
- Build small projects

---

## 📚 Learning Path Overview

### Beginner Track (8 topics)
```
Variables → Operators → Conditionals → Loops
     ↓
Lists → Strings → Functions → Dictionaries
```
**Time:** 4-6 hours total

### Intermediate Track (6 topics)
```
List Comprehensions → Lambda Functions → File I/O
                ↓
    Exception Handling → OOP → Modules
```
**Time:** 4-5 hours total

### Advanced Track (Data Science)
```
NumPy Basics → NumPy Advanced → Pandas Basics
             ↓
    Pandas Advanced → Matplotlib → Data Cleaning
```
**Time:** 5-7 hours total

**Total Learning Time:** 13-18 hours for complete curriculum

---

## 🎮 Interface Guide

### Left Panel: **Chat & Learning**
- 💬 **Chatbot:** Lessons, feedback, answers
- ❓ **Question Input:** Ask anything
- 🔘 **Ask Button:** Submit questions

### Right Panel: **Controls & Code**
- 📝 **Name Input:** Your name
- 📊 **Skill Level:** Choose your level
- ▶️ **Start Session:** Begin
- 📚 **Start New Lesson:** Next topic
- 💻 **Code Editor:** Write Python code
- ✅ **Submit Code:** Get feedback

---

## 🔍 What Happens Behind the Scenes

When you click **"Start New Lesson"**:

1. **Curriculum Agent** → Recommends next topic based on your progress
2. **Teacher Agent** → Generates personalized lesson using Gemini AI
3. **System** → Presents lesson with examples and exercise
4. **You** → Study and write code

When you click **"Submit Code"**:

1. **Validator** → Checks for dangerous code (security)
2. **Sandbox** → Executes your code safely (isolated)
3. **Evaluator Agent** → Analyzes correctness and quality
4. **Gemini AI** → Generates personalized feedback
5. **System** → Updates your progress in database

---

## 🎓 Completing Topics

### Scoring System
- **90-100:** Excellent! Strong understanding
- **70-89:** Good! Ready to move on
- **50-69:** Partial understanding, try again
- **0-49:** Needs more work, review lesson

### Progression
- **Score 70+** → Unlock next topic
- **Score <70** → Review and retry
- **Weak topics** → Automatically scheduled for review

### Progress Tracking
All your work is saved:
- ✅ Lessons completed
- ✅ Code submissions
- ✅ Scores achieved
- ✅ Time spent
- ✅ Conversation history

---

## ❓ Common Questions

**Q: How long does each lesson take?**  
A: 20-45 minutes depending on topic complexity

**Q: Can I skip topics?**  
A: Prerequisites must be completed first, but you can ask questions about any topic

**Q: What if I don't understand something?**  
A: Ask questions! The AI will explain in different ways until it clicks

**Q: Is my progress saved?**  
A: Yes! Everything is saved. You can close and resume anytime

**Q: Can I go back to previous lessons?**  
A: Yes, all lessons remain accessible in your chat history

**Q: What happens if my code doesn't work?**  
A: The AI will explain the error and help you fix it

**Q: Can I use this offline?**  
A: No, requires internet for the AI (Gemini API)

**Q: Is there a mobile version?**  
A: The web interface works on mobile browsers, but desktop is recommended for coding

---

## 🐛 Troubleshooting Quick Fixes

**Error: "GOOGLE_API_KEY not set"**
```bash
# Check .env file exists and has your key
cat .env
```

**Error: "Module not found"**
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

**Application won't start**
```bash
# Check Python version (needs 3.10+)
python --version

# Try verbose mode
python src/main.py --help
```

**Code execution fails**
```bash
# Check logs
cat logs/tutor.log
```

---

## 📊 Track Your Progress

View your stats in the database:

```bash
# Open database
sqlite3 data/tutor.db

# Check your progress
SELECT topic_id, mastery_score, status 
FROM progress 
WHERE learner_id = 'your_id';

# Exit
.exit
```

---

## 🎯 Success Checklist

After 1 hour, you should:
- [ ] Complete 1-2 beginner lessons
- [ ] Submit code successfully
- [ ] Ask at least 2 questions
- [ ] Understand variables and data types

After 1 day:
- [ ] Complete 3-4 lessons
- [ ] Write code independently
- [ ] Score 70+ on exercises
- [ ] Feel comfortable with basics

After 1 week:
- [ ] Complete beginner track
- [ ] Build small programs
- [ ] Debug errors independently
- [ ] Ready for intermediate topics

---

## 🎉 You're Ready!

Everything is set up. Time to start learning!

```bash
python src/main.py
```

**Remember:**
- 💪 Practice daily
- 🤔 Ask questions
- 🐛 Embrace errors
- 🎯 Stay consistent
- 🚀 Have fun!

---

## 📚 Next Steps After This Guide

1. **Start your first lesson**
2. **Complete the beginner track**
3. **Build a small project** (calculator, to-do list)
4. **Move to intermediate topics**
5. **Explore data science** (NumPy, Pandas)

---

## 🆘 Need Help?

- **Setup Issues:** See `SETUP.md`
- **Detailed Docs:** See `docs/` folder
- **API Reference:** See `docs/API_REFERENCE.md`
- **Logs:** Check `logs/tutor.log`

---

**Happy Learning! 🎓🐍**

*You've got an AI tutor, a complete curriculum, and all the tools you need. Now go build something amazing!*



