# 🎯 StepWise AI — Your Personal Goal Coach

> Any goal. One step at a time. Personalized for you. Powered by Claude AI.

**[🚀 Live Demo](https://prashanthduddukuri-nextstepai.hf.space)** · **[📊 Analytics](https://prashanthduddukuri-nextstepai.hf.space/analytics-page)**

---

## 🌟 What Is This?

StepWise AI is a personal goal coach that guides anyone through any goal — step by step. It remembers who you are, personalizes instructions to your level, and tracks your progress across sessions.

Whether you are a developer trying to deploy an app, a student learning Python, or someone creating their first Instagram account — StepWise AI breaks your goal into clear steps and guides you through each one.

---

## ✨ Features

- **Instagram-style UI** — clean, familiar, mobile-first design
- **Personalized steps** — instructions adapt to your experience level
- **Remembers you** — continues exactly where you left off
- **Smart suggestions** — recommends what to do next based on your profile
- **Related tips after questions** — every question shows tips, related goals, and similar questions
- **Full analytics dashboard** — see what goals users work on most, questions asked, daily activity
- **Works for everyone** — developers, job seekers, students, complete beginners

---

## 🧠 How It Works

```
You tell it your name + goal + experience level (once)
              ↓
You pick any goal or type your own
              ↓
Claude AI breaks it into 4-10 personalized steps
              ↓
One step shown at a time with detailed instructions
              ↓
Ask questions → get answers + related tips + suggestions
              ↓
Progress saved in browser — close and come back anytime
              ↓
Complete the goal → saved to your profile history
```

---

## 🛠 Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| Backend | FastAPI (Python) | Fast, modern, perfect for AI |
| AI | Claude API (claude-sonnet-4-5) | Best instruction following |
| Frontend | Vanilla HTML/CSS/JS | No build step, fast, mobile-first |
| Analytics | JSON file database | Simple, no setup needed |
| Deployment | Docker + Hugging Face Spaces | Free, always on |

---

## 🚀 Run Locally

### 1. Clone the repo
```bash
git clone https://github.com/prashanthduddukuri/nextstepai.git
cd nextstepai
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Add your API key
Create a `.env` file:
```
ANTHROPIC_API_KEY=your_key_here
ANALYTICS_KEY=your_analytics_password
```
Get your Claude API key at: https://console.anthropic.com

### 4. Run the server
```bash
uvicorn main:app --reload
```

### 5. Open in browser
```
http://localhost:8000
```

---

## 🐳 Run with Docker
```bash
docker build -t nextstepai .
docker run -p 8000:8000 \
  -e ANTHROPIC_API_KEY=your_key \
  -e ANALYTICS_KEY=your_password \
  nextstepai
```

---

## 📊 Analytics Dashboard

Visit `/analytics-page` on your live app.
Enter your `ANALYTICS_KEY` to see:
- Total users and unique users
- Most popular goals with bar charts
- Most asked questions
- Daily activity chart
- Recent questions list

---

## 📁 Project Structure

```
nextstepai/
├── main.py           ← FastAPI backend + Claude AI + analytics
├── index.html        ← Instagram-style frontend
├── analytics.html    ← Private analytics dashboard
├── requirements.txt  ← Python dependencies
├── Dockerfile        ← Container config
└── README.md         ← You are here
```

---

## 🔌 API Endpoints

| Method | Endpoint | What it does |
|--------|---------|--------------|
| GET | / | Serves the frontend |
| POST | /start | Creates personalized steps for a goal |
| POST | /guide | Returns detailed instructions for a step |
| POST | /ask | Answers questions + returns related suggestions |
| POST | /suggest | Returns personalized goal suggestions |
| POST | /track | Saves analytics events |
| GET | /analytics | Returns analytics data (protected) |
| GET | /health | Server health check |

---

## 💡 Example Goals It Handles

- Deploy my app on Hugging Face
- Create a GitHub profile from scratch
- Apply for an AI developer job
- Learn Python basics
- Write my resume
- Create an Instagram account
- Build my first RAG app
- Set up Docker on my computer

---

## 🔮 What Makes This Different From ChatGPT

| ChatGPT | StepWise AI |
|---------|-------------|
| Wall of text | One step at a time |
| You ask everything | It guides you proactively |
| Forgets you | Remembers your profile and progress |
| Same for everyone | Personalized to your level |
| No structure | Clear start → finish |
| No analytics | Full usage tracking |

---

## 🎯 Resume Description

```
StepWise AI — Personal AI Goal Coach                    2026
• Built AI agent that guides users through any goal step by step
• Personalized instructions based on user profile and experience level
• Instagram-style UI with persistent memory across sessions
• Smart suggestions after every question (tips, related goals, similar questions)
• Full analytics dashboard with charts and usage tracking
• Tech: Python, FastAPI, Claude API, Docker, Hugging Face Spaces
• Live: prashanthduddukuri-nextstepai.hf.space
```

---

## 📝 License

MIT — free to use, modify, and build on.

---

*Built by Prashanth Duddukuri — 2026*
