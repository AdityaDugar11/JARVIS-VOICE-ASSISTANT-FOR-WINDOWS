"""
JARVIS GOAT — Phase 6: Smart Research Assistant
Interview prep, study quiz mode, morning news digest,
and code review capabilities.
"""

import asyncio
import json
import os
import random
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict

from utils.logger import logger

DATA_DIR = Path(__file__).parent.parent / "data"
RESEARCH_FILE = DATA_DIR / "research_data.json"


class SmartResearch:
    """
    Smart Research Assistant — helps with interview prep,
    study quizzes, news digests, and code review.
    """

    def __init__(self, ollama=None, live_search=None):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self._ollama = ollama
        self._live_search = live_search
        self._data = self._load_data()
        self._quiz_state = None  # Active quiz session
        logger.info("Smart Research Assistant initialized")

    def set_ollama(self, ollama):
        """Set/update the Ollama client reference."""
        self._ollama = ollama

    def set_live_search(self, live_search):
        """Set/update the live search reference."""
        self._live_search = live_search

    def _load_data(self) -> dict:
        if RESEARCH_FILE.exists():
            try:
                with open(RESEARCH_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "interview_preps": [],
            "quiz_scores": {},
            "study_topics": [],
            "news_preferences": ["tech", "AI", "startups", "programming"],
        }

    def _save_data(self):
        try:
            with open(RESEARCH_FILE, 'w') as f:
                json.dump(self._data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Research data save error: {e}")

    # ══════════════════════════════════════════════════════════
    # ── INTERVIEW PREP ──
    # ══════════════════════════════════════════════════════════
    async def interview_prep(self, company: str, role: str = "SDE") -> str:
        """
        Research a company and prepare interview notes.
        Uses web search + LLM to create comprehensive prep.
        """
        if not self._ollama:
            return "Ollama chahiye interview prep ke liye."

        logger.info(f"Interview prep: {company} ({role})")

        # Step 1: Web search for company info
        search_results = ""
        if self._live_search:
            try:
                search_results = await self._live_search.search(
                    f"{company} company about products culture interview process {role}"
                )
            except Exception as e:
                logger.warning(f"Web search failed: {e}")
                search_results = f"Web search unavailable: {e}"

        # Step 2: Generate comprehensive prep using LLM
        prompt = f"""Prepare a comprehensive interview preparation guide for:
Company: {company}
Role: {role}

{f'Web Research: {search_results[:2000]}' if search_results else ''}

Create the following sections in Hinglish:
1. 🏢 Company Overview — kya karti hai, products, market
2. 💼 Role Expectations — {role} ke liye kya expect karte hain
3. 🔧 Technical Topics to Prepare — key topics with brief explanations
4. 📝 Common Interview Questions — 10 important questions with short answer hints
5. 💡 Tips & Culture Fit — company culture aur interview tips
6. 🎯 STAR Method Examples — 3 behavioral question frameworks

Keep it practical and actionable. Mix Hindi and English naturally."""

        try:
            result = await self._ollama.chat(
                messages=[{"role": "user", "content": prompt}],
                system_prompt="You are an expert career coach. Give practical, detailed interview prep in Hinglish.",
            )

            # Save prep
            self._data["interview_preps"].append({
                "company": company,
                "role": role,
                "date": datetime.now().isoformat(),
                "notes": result[:500],
            })
            self._save_data()

            return f"📋 Interview Prep: {company} ({role})\n\n{result}"

        except Exception as e:
            return f"Interview prep error: {e}"

    # ══════════════════════════════════════════════════════════
    # ── STUDY QUIZ MODE ──
    # ══════════════════════════════════════════════════════════
    async def start_quiz(self, topic: str, difficulty: str = "medium",
                         num_questions: int = 5) -> str:
        """Start a quiz on a topic."""
        if not self._ollama:
            return "Ollama chahiye quiz ke liye."

        prompt = f"""Generate exactly {num_questions} multiple choice questions on the topic: "{topic}"
Difficulty: {difficulty}

Format EXACTLY as JSON array:
[
  {{
    "question": "Question text here?",
    "options": ["A) option1", "B) option2", "C) option3", "D) option4"],
    "answer": "A",
    "explanation": "Brief explanation"
  }}
]

Generate questions in Hinglish (mix of Hindi and English).
Return ONLY the JSON array, nothing else."""

        try:
            result = await self._ollama.chat(
                messages=[{"role": "user", "content": prompt}],
                system_prompt="You generate quiz questions. Return ONLY valid JSON.",
            )

            # Parse JSON from response
            json_start = result.find('[')
            json_end = result.rfind(']') + 1
            if json_start >= 0 and json_end > json_start:
                questions = json.loads(result[json_start:json_end])
            else:
                return "Quiz generate nahi ho paya. Dobara try karo."

            self._quiz_state = {
                "topic": topic,
                "questions": questions,
                "current": 0,
                "score": 0,
                "total": len(questions),
                "answers": [],
            }

            return self._format_quiz_question()

        except json.JSONDecodeError:
            return "Quiz format error. Dobara try karo."
        except Exception as e:
            return f"Quiz error: {e}"

    def _format_quiz_question(self) -> str:
        """Format the current quiz question."""
        if not self._quiz_state:
            return "Koi quiz active nahi hai."

        q = self._quiz_state["questions"][self._quiz_state["current"]]
        num = self._quiz_state["current"] + 1
        total = self._quiz_state["total"]
        score = self._quiz_state["score"]

        lines = [
            f"📝 Quiz: {self._quiz_state['topic']} ({num}/{total}) | Score: {score}",
            "",
            f"❓ {q['question']}",
            "",
        ]
        for opt in q["options"]:
            lines.append(f"  {opt}")

        lines.append(f"\nBolo: A, B, C, ya D")
        return "\n".join(lines)

    async def answer_quiz(self, answer: str) -> str:
        """Submit an answer for the current quiz question."""
        if not self._quiz_state:
            return "Koi quiz active nahi hai. 'quiz start [topic]' bolo."

        answer = answer.strip().upper()
        if answer not in ['A', 'B', 'C', 'D']:
            return "A, B, C, ya D mein se ek bolo!"

        q = self._quiz_state["questions"][self._quiz_state["current"]]
        correct = q["answer"].strip().upper()
        is_correct = answer == correct

        if is_correct:
            self._quiz_state["score"] += 1

        response = ""
        if is_correct:
            response = f"✅ Sahi jawab! "
        else:
            response = f"❌ Galat! Sahi jawab: {correct}. "

        response += f"\n📖 {q.get('explanation', '')}\n"

        self._quiz_state["current"] += 1
        self._quiz_state["answers"].append({
            "question": q["question"],
            "given": answer,
            "correct": correct,
            "is_correct": is_correct,
        })

        # Check if quiz is complete
        if self._quiz_state["current"] >= self._quiz_state["total"]:
            score = self._quiz_state["score"]
            total = self._quiz_state["total"]
            pct = int((score / total) * 100) if total else 0

            # Save score
            today = datetime.now().strftime("%Y-%m-%d")
            topic = self._quiz_state["topic"]
            self._data.setdefault("quiz_scores", {}).setdefault(topic, []).append({
                "date": today, "score": score, "total": total, "pct": pct,
            })
            self._save_data()

            grade = "🏆 Excellent!" if pct >= 80 else "👍 Good" if pct >= 60 else "📚 Need practice"
            response += (
                f"\n{'='*40}\n"
                f"🎯 Quiz Complete: {topic}\n"
                f"Score: {score}/{total} ({pct}%)\n"
                f"Grade: {grade}\n"
            )
            self._quiz_state = None
        else:
            response += "\n" + self._format_quiz_question()

        return response

    # ══════════════════════════════════════════════════════════
    # ── MORNING NEWS DIGEST ──
    # ══════════════════════════════════════════════════════════
    async def morning_digest(self, topics: List[str] = None) -> str:
        """Generate a morning news/tech digest."""
        if not self._ollama:
            return "Ollama chahiye digest ke liye."

        topics = topics or self._data.get("news_preferences",
                                           ["tech", "AI", "programming"])

        # Web search for latest news
        news_data = ""
        if self._live_search:
            for topic in topics[:3]:
                try:
                    result = await self._live_search.search(
                        f"latest {topic} news today {datetime.now().strftime('%B %Y')}"
                    )
                    news_data += f"\n--- {topic} ---\n{result[:800]}\n"
                except Exception:
                    continue

        prompt = f"""Create a concise morning briefing digest in Hinglish based on these topics: {', '.join(topics)}

{f'Latest News Data: {news_data[:3000]}' if news_data else 'Note: No live news available, give general insights.'}

Format:
☀️ Good Morning Briefing — [Date]

For each topic:
📌 [Topic]: 2-3 key points in Hinglish

End with:
💡 Pro Tip: One actionable tip for today

Keep it brief, engaging, and under 500 words."""

        try:
            result = await self._ollama.chat(
                messages=[{"role": "user", "content": prompt}],
                system_prompt="You create engaging morning briefings in Hinglish. Be concise."
            )
            return result
        except Exception as e:
            return f"Digest error: {e}"

    # ══════════════════════════════════════════════════════════
    # ── CODE REVIEW ──
    # ══════════════════════════════════════════════════════════
    async def code_review(self, file_path: str) -> str:
        """Review a code file and suggest improvements."""
        if not self._ollama:
            return "Ollama chahiye code review ke liye."

        # Read file
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                code = f.read()
        except FileNotFoundError:
            return f"File nahi mili: {file_path}"
        except Exception as e:
            return f"File read error: {e}"

        if len(code) > 8000:
            code = code[:8000] + "\n... (truncated)"

        ext = os.path.splitext(file_path)[1]
        prompt = f"""Review this code file and give feedback in Hinglish:
File: {os.path.basename(file_path)} ({ext})

```
{code}
```

Provide:
1. 📊 Overall Quality Score (1-10)
2. ✅ Good Practices found
3. ⚠️ Issues & Bugs (if any)
4. 💡 Improvement Suggestions
5. 🔒 Security Concerns (if any)
6. 🚀 Performance Tips

Be specific with line references where possible."""

        try:
            result = await self._ollama.chat(
                messages=[{"role": "user", "content": prompt}],
                system_prompt="You are a senior code reviewer. Give actionable feedback in Hinglish.",
            )
            return f"📝 Code Review: {os.path.basename(file_path)}\n\n{result}"
        except Exception as e:
            return f"Code review error: {e}"

    def get_quiz_scores(self, topic: str = None) -> str:
        """Get quiz score history."""
        scores = self._data.get("quiz_scores", {})
        if not scores:
            return "Abhi tak koi quiz nahi diya."

        lines = ["📊 Quiz Score History"]
        for t, results in scores.items():
            if topic and topic.lower() not in t.lower():
                continue
            lines.append(f"\n📚 {t}:")
            for r in results[-5:]:  # Last 5
                lines.append(f"  {r['date']}: {r['score']}/{r['total']} ({r['pct']}%)")

        return "\n".join(lines)

    def get_status(self) -> dict:
        """Get research assistant status."""
        return {
            "quiz_active": bool(self._quiz_state),
            "quiz_topic": self._quiz_state["topic"] if self._quiz_state else None,
            "total_quizzes": sum(len(v) for v in self._data.get("quiz_scores", {}).values()),
            "interview_preps": len(self._data.get("interview_preps", [])),
        }
