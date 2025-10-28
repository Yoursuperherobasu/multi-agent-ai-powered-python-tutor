# ⚡ Quick Start Guide

Get up and running in 5 minutes!

## TL;DR (Too Long; Didn't Read)

```bash
# 1. Get API key from https://makersuite.google.com/app/apikey

# 2. Setup (one-time)
python3 -m venv venv
source venv/bin/activate              # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                  # Add your API key here
python scripts/setup_db.py

# 3. Run
python src/main.py

# 4. Open browser at http://localhost:7860
```

## Even Faster (Auto Setup)

**On macOS/Linux:**
```bash
chmod +x scripts/run.sh
./scripts/run.sh
```

**On Windows:**
```bash
scripts\run.bat
```

The script will:
- ✅ Create virtual environment
- ✅ Install dependencies
- ✅ Setup .env file
- ✅ Initialize database
- ✅ Start the application

## First Time Usage

1. **Enter your name** (e.g., "Alex")
2. **Select skill level:**
   - **Beginner** → Never coded before
   - **Intermediate** → Know basics, want to improve
   - **Advanced** → Ready for data science

3. **Click "Start Session"**

4. **Click "Start New Lesson"** to begin your first lesson!

## Example Interaction

**Lesson 1: Variables**

The AI will teach you about variables with examples.

**Exercise:** Create a variable called `name` with your name and print it.

**Your code:**
```python
name = "Alex"
print(name)
```

**Submit** → Get instant feedback! ✅

## What to Do Next

- 📚 **Complete lessons sequentially** - Each builds on the previous
- 💬 **Ask questions anytime** - Type in the question box
- 💻 **Practice coding** - Write code in the editor
- 🔄 **Learn from mistakes** - The AI helps you understand errors

## Common Questions

**Q: How long does each lesson take?**
A: 20-45 minutes depending on the topic

**Q: Can I skip topics?**
A: The system teaches prerequisites first, but you can ask questions about any topic

**Q: What if I get stuck?**
A: Ask the AI! It's designed to help explain concepts

**Q: Is my code saved?**
A: Yes! All your progress and submissions are saved in the database

**Q: Can I use this offline?**
A: No, it requires internet to connect to the Gemini AI API

## Tips for Best Learning Experience

1. **🎯 Be consistent** - Learn 30 minutes daily > 3 hours once a week
2. **💭 Don't just copy** - Type code yourself to build muscle memory
3. **🤔 Ask "why"** - Understanding > memorization
4. **🐛 Debug actively** - Errors are learning opportunities
5. **🔁 Review weak topics** - The AI will recommend topics for review

## Keyboard Shortcuts

- **Enter** in question box → Ask question
- **Ctrl/Cmd + Enter** in code editor → Would submit (not implemented yet)

## Your Learning Path

```
Beginner Path:
Variables → Operators → Conditionals → Loops → 
Lists → Strings → Functions → Dictionaries

Intermediate Path:
List Comprehensions → Lambda Functions → File I/O → 
Exception Handling → OOP Basics → Modules

Advanced Path (Data Science):
NumPy Basics → Pandas Basics → Data Visualization → 
Advanced Pandas → Data Cleaning → ML Intro
```

## Need Help?

**Error messages?** → Check `logs/tutor.log`

**Setup issues?** → See `SETUP.md` for detailed troubleshooting

**Questions about the system?** → Read `docs/BRD.md` and `docs/SDD.md`

---

**🚀 Ready? Let's start learning!**

```bash
python src/main.py
```

Then open: http://localhost:7860


