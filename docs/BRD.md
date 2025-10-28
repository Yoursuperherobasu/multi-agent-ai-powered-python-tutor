# 🧩 BUSINESS REQUIREMENTS DOCUMENT (BRD)

## 📘 Project Title

**AI-Powered Python Mentor**
*An Adaptive, Interactive, and Self-Designing AI Tutor for Python & Data Science Learning*

---

## 🧠 1. Project Overview

The **AI-Powered Python Mentor** is a personalized, interactive learning system that teaches Python programming from beginner to advanced (data science–focused) using a generative AI model.
Unlike static platforms like Udemy or Coursera, it **designs its own lessons dynamically**, **teaches incrementally**, evaluates user-submitted code, and **tracks learning progress automatically**.

It acts as a **24×7 intelligent teacher**, offering theory, examples, coding tasks, evaluation, and conversational explanations—all in real time.

---

## 🎯 2. Objectives

| Goal                             | Description                                                                            |
| -------------------------------- | -------------------------------------------------------------------------------------- |
| **Personalized Learning**        | Adaptive lessons tailored to learner's skill level (Beginner, Intermediate, Advanced). |
| **Incremental Mastery**          | Teaches step by step; only moves forward when prior concept is mastered.               |
| **Interactive Code Practice**    | Learners code directly in the chat; LLM checks and provides feedback.                  |
| **Persistent Progress Tracking** | Saves session data; resumes next time where learner left off.                          |
| **Conversational Support**       | Learners can ask questions anytime about syntax, logic, or related topics.             |
| **Data Science Focus**           | Curriculum extends to Numpy, Pandas, Matplotlib, and basic ML workflows.               |

---

## 🧩 3. Key Features

| Category                  | Feature                   | Description                                                 |
| ------------------------- | ------------------------- | ----------------------------------------------------------- |
| **Learning Engine**       | Self-generated lessons    | Gemini dynamically generates content and exercises.         |
|                           | Adaptive difficulty       | Difficulty scales based on learner's mastery.               |
|                           | Knowledge retention loop  | Repeats weak areas and reinforces with spaced recall.       |
| **Practice & Evaluation** | Real-time code evaluation | Runs code safely and provides human-like feedback.          |
|                           | Conceptual grading        | Evaluates logic, syntax, and clarity, not just output.      |
| **User Experience**       | Chat-based UI             | Built on Gradio for simplicity and ease of use.             |
|                           | Voice mode (future)       | Speak and listen for natural learning.                      |
| **Progress Management**   | Memory storage            | Tracks topics, progress, and weak areas.                    |
|                           | Resume state              | Automatically resumes unfinished lessons.                   |
| **Intelligence Layer**    | CrewAI orchestration      | Multiple AI agents manage teaching, evaluation, and memory. |
|                           | Contextual awareness      | Learner can ask any question anytime without breaking flow. |

---

## 🧩 4. System Architecture Overview

```
+---------------------------+
|        Gradio UI          |
|  (Chat + Code Editor)     |
+-------------+-------------+
              |
              v
+---------------------------+
|     CrewAI Orchestrator   |
|---------------------------|
| TeacherAgent  |  MemoryAgent |
+--------+------+--------------+
         |
         v
+---------------------------+
|  Google Gemini Flash API  |
|  (LLM - Teaching Brain)   |
+---------------------------+
         |
         v
+---------------------------+
| Local Memory (SQLite/JSON)|
|  Progress, History, State |
+---------------------------+
         |
         v
+---------------------------+
| Optional Vector DB (FAISS)|
|  Retrieve past lessons,   |
|  examples, feedback       |
+---------------------------+
```

---

## 🧩 5. Components & Tools

| Component                     | Technology / Library                    | Role                                                |
| ----------------------------- | --------------------------------------- | --------------------------------------------------- |
| **Frontend UI**               | **Gradio**                              | Chat interface, code editor, progress visualization |
| **Core AI Engine**            | **Google Generative AI (Gemini Flash)** | Generates lessons, explanations, and feedback       |
| **Agent Framework**           | **CrewAI**                              | Manages multi-agent orchestration and memory        |
| **Data Store**                | **SQLite or TinyDB**                    | Stores progress, topics, and practice scores        |
| **Optional Retrieval**        | **FAISS / ChromaDB**                    | Semantic recall of past interactions                |
| **Code Evaluation**           | Python `exec()` in sandbox / subprocess | Runs and validates learner's code                   |
| **Authentication (optional)** | Firebase Auth / OAuth                   | Multi-user login if expanded to public use          |
| **Session Persistence**       | Local JSON or DB                        | Resumes session and recalls prior learning state    |
| **Hosting (future)**          | Hugging Face Spaces / AWS / GCP         | Publicly deployable version                         |

---

## 🧩 6. Functional Requirements

| ID   | Requirement                     | Description                                              |
| ---- | ------------------------------- | -------------------------------------------------------- |
| FR1  | **Initialize learner session**  | Detect or ask skill level; create initial learning plan. |
| FR2  | **Generate lesson dynamically** | Gemini Flash generates next lesson automatically.        |
| FR3  | **Present code challenge**      | AI gives learner a code problem.                         |
| FR4  | **Evaluate learner code**       | Executes and grades learner submission.                  |
| FR5  | **Provide feedback**            | Explains mistakes, suggests improvements.                |
| FR6  | **Update progress memory**      | CrewAI logs completion, weak topics, and strengths.      |
| FR7  | **Adapt difficulty**            | Adjusts challenge based on learner performance.          |
| FR8  | **Allow free chat**             | Learner may ask any question during or after lessons.    |
| FR9  | **Resume session**              | Continue from last saved state automatically.            |
| FR10 | **Summarize progress**          | Weekly or session-wise progress summary report.          |

---

## ⚙️ 7. Non-Functional Requirements

| Category          | Specification                                               |
| ----------------- | ----------------------------------------------------------- |
| **Performance**   | Lesson generation < 3 seconds, code evaluation < 2 seconds. |
| **Scalability**   | Should support multiple concurrent learners.                |
| **Reliability**   | Auto-save progress every 2 minutes.                         |
| **Security**      | Code executed in isolated sandbox.                          |
| **Usability**     | Clean Gradio UI with code editor and progress bar.          |
| **Extensibility** | Plug-in structure for adding new topics or skills.          |

---

## 🧩 8. Teaching Framework Logic

| Step                      | Description                                                |
| ------------------------- | ---------------------------------------------------------- |
| 1️⃣ **Initialize**        | Ask user skill level and goals (e.g., data science).       |
| 2️⃣ **Generate Lesson**   | LLM chooses next most relevant concept (autonomously).     |
| 3️⃣ **Teach Briefly**     | 2–3 paragraphs + code example.                             |
| 4️⃣ **Ask Practice Code** | Generate simple-to-moderate coding task.                   |
| 5️⃣ **Evaluate**          | Run learner's code → give correctness + hint.              |
| 6️⃣ **Store & Score**     | Update local DB: topic, score, next lesson plan.           |
| 7️⃣ **Adapt or Advance**  | If weak → repeat with variation; if strong → next concept. |

---

## 🧩 9. Example Lesson Flow

**Topic:** Loops in Python
**Gemini Output:**

> Today, let's learn about "for loops".
> Example:
>
> ```python
> for i in range(5):
>     print(i)
> ```
>
> Practice: Write code to print squares of numbers from 1 to 5.

**Learner submits:**

```python
for i in range(1,6):
    print(i*i)
```

**EvaluatorAgent feedback:**

> ✅ Correct! You used range and multiplication correctly.
> Let's move to list comprehension next.

**Memory update:**
`{ "topic": "loops", "score": 100, "next_topic": "list_comprehension" }`

---

## 🧩 10. Future Enhancements

| Feature                          | Description                                              |
| -------------------------------- | -------------------------------------------------------- |
| **Voice tutor**                  | Add speech-to-text + TTS for spoken explanations.        |
| **Gamification**                 | Add XP, levels, and daily coding streaks.                |
| **Multi-user classes**           | Group sessions with shared progress analytics.           |
| **Notebook integration**         | Sync code with Colab or Jupyter.                         |
| **Data Science mini-projects**   | e.g., "Analyze Titanic dataset using Pandas".            |
| **LangGraph or AutoGen upgrade** | Replace CrewAI orchestration for graph-based agent flow. |

---

## 🧩 11. Success Metrics

| Metric                       | Target                        |
| ---------------------------- | ----------------------------- |
| Lesson completion rate       | >80% users finish each module |
| Average accuracy improvement | +30% after 3 sessions         |
| User engagement              | >10 min average session       |
| Learner retention            | 70% return next day           |
| Concept recall accuracy      | >85% in review quizzes        |

---

## 🧩 12. Tech Stack Summary

| Layer                  | Technology                                              |
| ---------------------- | ------------------------------------------------------- |
| **Frontend (UI)**      | Gradio, HTML/CSS (optional)                             |
| **Backend (Logic)**    | Python (FastAPI optional)                               |
| **AI Layer**           | Google Gemini Flash (via `google-generativeai` SDK)     |
| **Agent Framework**    | CrewAI                                                  |
| **Database**           | SQLite / TinyDB / JSON                                  |
| **Optional Retrieval** | FAISS / ChromaDB                                        |
| **Deployment**         | Local / Hugging Face Spaces / AWS EC2 / Streamlit Cloud |
| **Version Control**    | Git + GitHub                                            |
| **Auth (Optional)**    | Firebase / Google OAuth                                 |
| **Voice (Optional)**   | Google Speech-to-Text / gTTS                            |

---

## 🧩 13. Development Roadmap

| Phase                            | Duration | Deliverables                                                            |
| -------------------------------- | -------- | ----------------------------------------------------------------------- |
| **Phase 1 – MVP**                | 2 weeks  | CrewAI + Gemini integration, chat-based teaching loop, progress storage |
| **Phase 2 – Smart Tutor**        | 3 weeks  | Adaptive difficulty, evaluation logic, Gradio UI                        |
| **Phase 3 – Data Science Track** | 2 weeks  | Add Pandas, Numpy, Matplotlib lessons                                   |
| **Phase 4 – Persistence**        | 1 week   | SQLite-based progress tracking                                          |
| **Phase 5 – UX & Expansion**     | 3 weeks  | Dashboard, gamification, optional voice mode                            |

---

## 🧩 14. Risks & Mitigations

| Risk                  | Mitigation                                              |
| --------------------- | ------------------------------------------------------- |
| Model hallucination   | Use structured teaching prompts and verification logic. |
| Code execution safety | Sandbox environment using subprocess isolation.         |
| Session loss          | Auto-save state every session.                          |
| LLM cost              | Use Gemini Flash (low-latency, affordable).             |
| Memory overload       | Use lightweight CrewAI with local DB caching.           |

---

## 🧩 15. Expected Outcome

* A **fully autonomous AI tutor** capable of teaching Python incrementally from zero to data science.
* Learners experience **interactive, hands-on education** guided by AI like a human mentor.
* Scalable architecture for academic use, coding bootcamps, and self-paced learning platforms.

---


