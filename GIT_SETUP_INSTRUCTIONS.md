# Git & GitHub Setup Instructions

## Step-by-Step Guide to Push Project to GitHub

### Prerequisites
- ✅ You have a GitHub account
- ✅ Git is installed on your system
- ✅ You're in the project directory: `Python_Tutor_AI_Agent`

---

## Step 1: Verify No API Keys Are Exposed

Before pushing, let's make sure no secrets are in the code:

```bash
# Check if .env file exists and is ignored
ls -la .env

# If .env exists, it's good (it should be gitignored)
# If you see any API keys in the output, stop and remove them first!
```

✅ **Good**: `.env` file exists and will be ignored  
❌ **Bad**: Any `.env` file or API keys in tracked files

---

## Step 2: Check Current Git Status

```bash
# See what files are tracked/modified
git status
```

---

## Step 3: Add All Files (Except Ignored Ones)

```bash
# Add all files to staging
git add .

# Verify what will be committed (check no .env files!)
git status
```

**Expected**: You should see:
- ✅ All `.py` files
- ✅ `README.md`, `PROJECT_OVERVIEW.md`
- ✅ `requirements.txt`
- ✅ `docs/` folder
- ❌ NO `.env` file
- ❌ NO `venv/` folder
- ❌ NO `data/` folder
- ❌ NO `logs/` folder

---

## Step 4: Make Your First Commit

```bash
git commit -m "Initial commit: Multi-Agent AI-Powered Python Tutor

- Complete 30-day Python learning curriculum
- Multi-agent system with CrewAI (Teacher, Evaluator, Curriculum)
- RAG-powered context-aware Q&A using FAISS vector database
- Secure code sandbox with real-time evaluation
- Progress tracking and adaptive learning
- Professional Gradio UI with academic theme
- Production-ready with comprehensive documentation"
```

---

## Step 5: Create GitHub Repository

### Option A: Using GitHub Website (Recommended)

1. **Go to GitHub**: https://github.com
2. **Click the "+" icon** (top right) → "New repository"
3. **Repository settings**:
   - **Name**: `multi-agent-ai-powered-python-tutor`
   - **Description**: *(Use the marketing description below)*
   - **Visibility**: Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
4. **Click "Create repository"**

### Option B: Using GitHub CLI (If Installed)

```bash
# Install GitHub CLI first if needed: brew install gh (Mac) or see https://cli.github.com
gh auth login

# Create repository
gh repo create multi-agent-ai-powered-python-tutor --public --source=. --remote=origin --push
```

---

## Step 6: Connect Local Repository to GitHub

After creating the repo on GitHub, you'll see instructions. Use these commands:

```bash
# Add GitHub as remote origin
git remote add origin https://github.com/YOUR_USERNAME/multi-agent-ai-powered-python-tutor.git

# Verify remote is set
git remote -v
```

**Replace `YOUR_USERNAME`** with your actual GitHub username!

---

## Step 7: Push Your Code

```bash
# Rename branch to main (GitHub standard)
git branch -M main

# Push to GitHub
git push -u origin main
```

You may be prompted for:
- **Username**: Your GitHub username
- **Password**: Use a **Personal Access Token** (not your GitHub password)

### Creating Personal Access Token (If Needed)

1. Go to: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Name: "Python Tutor Push"
4. Select scopes: ✅ `repo` (full control)
5. Generate and copy the token
6. Use this token as your password when pushing

---

## Step 8: Verify Push

1. **Visit your repo**: `https://github.com/YOUR_USERNAME/multi-agent-ai-powered-python-tutor`
2. **Verify**:
   - ✅ All files are there
   - ✅ NO `.env` file visible
   - ✅ README.md displays correctly
   - ✅ Description shows your marketing text

---

## Step 9: Update Repository Description (If Needed)

1. Go to your repo on GitHub
2. Click the ⚙️ (gear icon) next to "About"
3. Add the marketing description (see below)
4. Add topics: `python`, `ai`, `education`, `machine-learning`, `crewai`, `gradio`, `rag`, `vector-database`
5. Save

---

## Marketing Description for GitHub Repository

Copy this into your GitHub repo description:

```
🧠 AI-Powered Python Tutor with Multi-Agent System | Learn Python through interactive lessons, real-time code evaluation, and personalized teaching. Features 30-day structured curriculum, RAG-powered Q&A, secure code sandbox, and adaptive learning powered by Google Gemini & CrewAI.
```

---

## Future Git Workflow

### Making Changes

```bash
# 1. Make your changes
# 2. Check status
git status

# 3. Add changes
git add .

# 4. Commit
git commit -m "Description of your changes"

# 5. Push
git push
```

### Creating Branches

```bash
# Create new branch
git checkout -b feature/new-feature

# Make changes, commit
git add .
git commit -m "Add new feature"

# Push branch
git push -u origin feature/new-feature

# Create Pull Request on GitHub
```

---

## Troubleshooting

### Error: "remote origin already exists"
```bash
# Remove existing remote
git remote remove origin

# Add again
git remote add origin https://github.com/YOUR_USERNAME/multi-agent-ai-powered-python-tutor.git
```

### Error: "Permission denied"
- Use Personal Access Token instead of password
- Make sure token has `repo` scope

### Error: "Everything up-to-date" but files missing
```bash
# Force push (only if you're sure!)
git push -f origin main
```

---

## ✅ Checklist Before Pushing

- [ ] No `.env` file is being tracked
- [ ] No API keys in code files
- [ ] `venv/` is not tracked
- [ ] `data/` folder is not tracked
- [ ] `logs/` folder is not tracked
- [ ] All files compile without errors
- [ ] README.md is complete
- [ ] PROJECT_OVERVIEW.md is included

---

**Ready to push! Follow the steps above. 🚀**

