import os
import uuid
import json
from datetime import datetime
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
from typing import Optional
import anthropic

app = FastAPI(title="StepWise AI v3")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── SIMPLE FILE-BASED DATABASE ──────────────────────────────
DB_FILE = "analytics_db.json"

def load_db():
    if not os.path.exists(DB_FILE):
        return {
            "users": [],
            "goals_started": [],
            "goals_completed": [],
            "steps_completed": [],
            "questions": [],
            "sessions": []
        }
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except:
        return {
            "users": [],
            "goals_started": [],
            "goals_completed": [],
            "steps_completed": [],
            "questions": [],
            "sessions": []
        }

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=2)

def track_event(event_type: str, data: dict):
    db = load_db()
    entry = {
        "id": str(uuid.uuid4())[:8],
        "timestamp": datetime.now().isoformat(),
        **data
    }
    if event_type in db:
        db[event_type].append(entry)
    save_db(db)

# ── IN-MEMORY SESSIONS ───────────────────────────────────────
sessions = {}

def get_client():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="API key not configured.")
    return anthropic.Anthropic(api_key=api_key)

# ── MODELS ───────────────────────────────────────────────────

class Profile(BaseModel):
    name: str
    goal: str
    level: str
    background: str

class TrackRequest(BaseModel):
    event: str
    data: dict = {}

class StartGoalRequest(BaseModel):
    goal: str
    profile: Profile

class StepRequest(BaseModel):
    session_id: str
    step_index: int
    profile: Profile

class QuestionRequest(BaseModel):
    session_id: str
    step_index: int
    question: str
    profile: Profile

class SuggestRequest(BaseModel):
    profile: Profile
    completed_goals: list = []

# ── ENDPOINTS ────────────────────────────────────────────────

@app.get("/")
def serve_frontend():
    return FileResponse("index.html", media_type="text/html")

@app.get("/analytics-page")
def serve_analytics():
    return FileResponse("analytics.html", media_type="text/html")

@app.post("/track")
async def track(req: TrackRequest):
    """Save any user event to the database"""
    try:
        track_event(req.event, req.data)
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.get("/analytics")
async def get_analytics(key: str = Query(...)):
    """Return analytics data — protected by secret key"""
    secret = os.environ.get("ANALYTICS_KEY", "stepwise2026")
    if key != secret:
        raise HTTPException(status_code=403, detail="Invalid key.")

    db = load_db()

    # Most popular goals
    goal_counts = {}
    for g in db.get("goals_started", []):
        goal = g.get("goal", "Unknown")
        goal_counts[goal] = goal_counts.get(goal, 0) + 1
    top_goals = sorted(goal_counts.items(), key=lambda x: x[1], reverse=True)[:10]

    # Most asked questions
    q_counts = {}
    for q in db.get("questions", []):
        question = q.get("question", "")[:60]
        q_counts[question] = q_counts.get(question, 0) + 1
    top_questions = sorted(q_counts.items(), key=lambda x: x[1], reverse=True)[:10]

    # Unique users
    unique_users = list(set([u.get("name", "") for u in db.get("users", [])]))

    # Step completion times
    step_times = []
    for s in db.get("steps_completed", []):
        if s.get("time_seconds"):
            step_times.append(s["time_seconds"])
    avg_step_time = round(sum(step_times) / len(step_times)) if step_times else 0

    # Daily activity (last 7 days)
    from collections import defaultdict
    daily = defaultdict(int)
    all_events = (
        db.get("goals_started", []) +
        db.get("questions", []) +
        db.get("steps_completed", [])
    )
    for event in all_events:
        ts = event.get("timestamp", "")
        if ts:
            day = ts[:10]
            daily[day] += 1
    daily_sorted = sorted(daily.items())[-7:]

    return {
        "summary": {
            "total_users": len(db.get("users", [])),
            "unique_users": len(unique_users),
            "goals_started": len(db.get("goals_started", [])),
            "goals_completed": len(db.get("goals_completed", [])),
            "steps_completed": len(db.get("steps_completed", [])),
            "questions_asked": len(db.get("questions", [])),
            "avg_step_time_seconds": avg_step_time,
        },
        "top_goals": top_goals,
        "top_questions": top_questions,
        "daily_activity": daily_sorted,
        "recent_questions": [
            q.get("question", "") for q in db.get("questions", [])[-20:]
        ][::-1],
    }

@app.post("/suggest")
async def suggest_goals(req: SuggestRequest):
    try:
        completed_text = ""
        if req.completed_goals:
            completed_text = f"Already completed: {', '.join(req.completed_goals[-5:])}"

        prompt = f"""Personal coach for {req.profile.name}.
Their goal: {req.profile.goal}
Level: {req.profile.level}
Background: {req.profile.background}
{completed_text}

Suggest 6 specific actionable goals. Mix career, tech, learning, personal.
Under 8 words each.
Return ONLY JSON array. No markdown.
Example: ["Create LinkedIn profile", "Learn Python basics"]"""

        message = get_client().messages.create(
            model="claude-sonnet-4-5",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )
        text = message.content[0].text.strip()
        if "```" in text:
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        suggestions = json.loads(text.strip())
        return {"suggestions": suggestions}
    except:
        return {"suggestions": [
            "Create a GitHub profile",
            "Build your first AI project",
            "Write your resume",
            "Apply for your first job",
            "Deploy an app online",
            "Learn Python basics"
        ]}

@app.post("/start")
async def start_goal(req: StartGoalRequest):
    try:
        level_desc = {
            "beginner": "complete beginner — very simple steps",
            "some_experience": "intermediate — knows basics",
            "advanced": "experienced — technical language ok"
        }.get(req.profile.level, "beginner")

        prompt = f"""Create personalized steps for {req.profile.name}.
Level: {level_desc}
Background: {req.profile.background}
Goal: "{req.goal}"

4-10 clear steps. One action each. Under 10 words per step.
Return ONLY JSON array. No markdown."""

        message = get_client().messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}],
        )
        text = message.content[0].text.strip()
        if "```" in text:
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        steps = json.loads(text.strip())

        session_id = str(uuid.uuid4())
        sessions[session_id] = {
            "goal": req.goal,
            "steps": steps,
            "profile": req.profile.dict(),
        }

        # Track
        track_event("goals_started", {
            "goal": req.goal,
            "name": req.profile.name,
            "level": req.profile.level,
        })

        return {
            "session_id": session_id,
            "goal": req.goal,
            "steps": steps,
            "total_steps": len(steps),
        }
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Could not generate steps. Please try again.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/guide")
async def get_step_guide(req: StepRequest):
    try:
        if req.session_id not in sessions:
            raise HTTPException(status_code=404, detail="Session not found.")

        session = sessions[req.session_id]
        steps = session["steps"]
        goal = session["goal"]
        current_step = steps[req.step_index]

        level_desc = {
            "beginner": "complete beginner — explain everything simply",
            "some_experience": "intermediate — knows basics",
            "advanced": "experienced — concise and technical"
        }.get(req.profile.level, "beginner")

        prompt = f"""Guide {req.profile.name} through this step.
Goal: "{goal}"
Level: {level_desc}
Step {req.step_index + 1} of {len(steps)}: "{current_step}"

Clear friendly instructions for THIS step only.
Address them as {req.profile.name}.
Exact clicks and actions.
Common problems and fixes.
What they see when done.
Max 120 words."""

        message = get_client().messages.create(
            model="claude-sonnet-4-5",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )

        return {
            "step_index": req.step_index,
            "step_title": current_step,
            "step_num": req.step_index + 1,
            "total_steps": len(steps),
            "guide": message.content[0].text.strip(),
            "is_last": req.step_index == len(steps) - 1,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/ask")
async def ask_question(req: QuestionRequest):
    try:
        if req.session_id not in sessions:
            raise HTTPException(status_code=404, detail="Session not found.")

        session = sessions[req.session_id]
        steps = session["steps"]
        goal = session["goal"]
        current_step = steps[req.step_index] if req.step_index < len(steps) else "final step"

        # Track question
        track_event("questions", {
            "question": req.question,
            "goal": goal,
            "step": current_step,
            "name": req.profile.name,
        })

        # Get answer + related suggestions in one call
        prompt = f"""You are helping {req.profile.name} (level: {req.profile.level}).
Goal: "{goal}"
Current step: "{current_step}"
Question: "{req.question}"

Respond in JSON format only:
{{
  "answer": "clear helpful answer in max 80 words",
  "related_tips": ["tip 1", "tip 2"],
  "related_goals": ["goal suggestion 1", "goal suggestion 2"],
  "similar_questions": ["related question 1", "related question 2"]
}}

Make everything relevant to their question and current context.
Return ONLY the JSON. No markdown."""

        message = get_client().messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}],
        )

        text = message.content[0].text.strip()
        if "```" in text:
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]

        result = json.loads(text.strip())
        return result

    except json.JSONDecodeError:
        return {
            "answer": "I had trouble formatting my response. Please try asking again.",
            "related_tips": [],
            "related_goals": [],
            "similar_questions": []
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/complete-step")
async def complete_step(req: StepRequest):
    """Track step completion"""
    try:
        if req.session_id in sessions:
            session = sessions[req.session_id]
            track_event("steps_completed", {
                "goal": session["goal"],
                "step_index": req.step_index,
                "name": req.profile.name,
            })
        return {"ok": True}
    except:
        return {"ok": True}

@app.get("/health")
def health():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    db = load_db()
    return {
        "status": "ok",
        "sessions_active": len(sessions),
        "api_key_set": bool(api_key),
        "total_events": sum(len(v) for v in db.values()),
    }
