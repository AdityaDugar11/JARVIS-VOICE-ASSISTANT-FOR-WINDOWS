"""
JARVIS GOAT — Phase 4: Deep Learning Personality
Emotional intelligence, behavioral learning, and memory palace.

Features:
  - Emotional Intelligence: detect mood from text, adapt responses
  - Behavioral Learning: learn routines, predict needs
  - Memory Palace: long-term episodic memory, knowledge graph, recall
"""

import json
import os
import re
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Tuple
from collections import Counter

from utils.logger import logger

# ── Paths ────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERSONALITY_DIR = os.path.join(PROJECT_ROOT, "data", "personality")
EMOTION_LOG = os.path.join(PERSONALITY_DIR, "emotion_log.json")
ROUTINE_DB = os.path.join(PERSONALITY_DIR, "routines.json")
PREFERENCES_DB = os.path.join(PERSONALITY_DIR, "preferences.json")
EPISODES_DB = os.path.join(PERSONALITY_DIR, "episodes.json")
KNOWLEDGE_GRAPH = os.path.join(PERSONALITY_DIR, "knowledge_graph.json")
IMPORTANT_DATES = os.path.join(PERSONALITY_DIR, "important_dates.json")

os.makedirs(PERSONALITY_DIR, exist_ok=True)

# ── Emotion Keywords (Hinglish + English) ────────────────────
EMOTION_PATTERNS = {
    "happy": [
        "khush", "happy", "maza", "badhiya", "awesome", "great", "amazing",
        "excellent", "fantastic", "wonderful", "love it", "perfect", "accha",
        "sexy", "lit", "fire", "best", "shandaar", "zabardast", "mast",
        "haha", "lol", "😂", "😄", "🎉", "yay", "woohoo", "excited",
    ],
    "sad": [
        "sad", "dukhi", "upset", "udaas", "low", "depressed", "down",
        "miss", "lonely", "akela", "bura", "kharab", "disappointed",
        "cry", "rona", "😢", "😔", "😞", "broken", "hurt", "dard",
    ],
    "frustrated": [
        "frustrated", "irritated", "gussa", "angry", "annoyed", "ugh",
        "pagal", "stupid", "kyu nahi", "not working", "kaam nahi",
        "problem", "issue", "error", "bug", "fix", "hate", "terrible",
        "worst", "bakwas", "bekar", "chutiya", "saala", "damn", "shit",
    ],
    "excited": [
        "excited", "josh", "pumped", "hyped", "cant wait", "amazing news",
        "omg", "wow", "unbelievable", "incredible", "bhai bhai", "let's go",
        "arre wah", "kya baat", "rock", "party", "celebration",
    ],
    "tired": [
        "tired", "thaka", "sleepy", "exhausted", "neend", "soja",
        "rest", "break", "aaraam", "bore", "bored", "lazy", "sust",
    ],
    "stressed": [
        "stress", "tension", "pressure", "deadline", "urgent", "jaldi",
        "panic", "anxiety", "nervous", "worried", "chinta", "fikar",
    ],
    "curious": [
        "how", "why", "what", "kaise", "kyu", "kya", "explain",
        "tell me", "batao", "samjhao", "curious", "interested",
    ],
    "grateful": [
        "thanks", "thank you", "shukriya", "dhanyavaad", "appreciate",
        "helpful", "lifesaver", "saved", "best assistant", "love you",
    ],
}

# Response tone adapters
EMOTION_RESPONSES = {
    "happy": {
        "tone": "enthusiastic and celebratory",
        "prefix": ["Arre wah!", "Kya baat hai, Boss!", "Badhiya!"],
        "energy": "high",
    },
    "sad": {
        "tone": "gentle, empathetic, and supportive",
        "prefix": ["Koi baat nahi, Boss", "Main hoon na", "Sab theek hoga"],
        "energy": "low",
        "suggest": "play_calming_music",
    },
    "frustrated": {
        "tone": "calm, reassuring, and solution-focused",
        "prefix": ["Samajh raha hoon", "Ek kaam karo", "Tension mat lo"],
        "energy": "moderate",
        "simplify": True,
    },
    "excited": {
        "tone": "matching high energy, enthusiastic",
        "prefix": ["Let's gooo!", "Haan bhai!", "Full josh!"],
        "energy": "very_high",
    },
    "tired": {
        "tone": "gentle and caring",
        "prefix": ["Boss, thoda rest le lo", "Chai piyo na"],
        "energy": "low",
        "suggest": "suggest_break",
    },
    "stressed": {
        "tone": "calming and organized",
        "prefix": ["Deep breath lo", "Ek ek karke karte hain"],
        "energy": "calm",
        "suggest": "play_calming_music",
    },
    "curious": {
        "tone": "teacher-like, thorough but clear",
        "prefix": ["Accha sawaal!", "Batata hoon"],
        "energy": "moderate",
    },
    "grateful": {
        "tone": "warm and humble",
        "prefix": ["Arre, meri duty hai!", "Apke liye kuch bhi, Boss"],
        "energy": "warm",
    },
}


class DeepPersonality:
    """
    Phase 4: Deep Learning Personality System.
    Emotional intelligence + behavioral learning + memory palace.
    """

    def __init__(self, memory_db=None):
        self.memory_db = memory_db  # MemoryDB instance

        # Emotion tracking
        self._emotion_log: List[dict] = []
        self._current_emotion = "neutral"
        self._emotion_history: List[str] = []  # Rolling last 20

        # Behavioral patterns
        self._routines: Dict[str, dict] = {}  # hour -> typical actions
        self._action_log: List[dict] = []     # timestamped action log
        self._preferences: Dict[str, any] = {}

        # Memory palace
        self._episodes: List[dict] = []  # Episodic memories (key conversations)
        self._knowledge_graph: Dict[str, dict] = {}  # topic -> connections
        self._important_dates: List[dict] = []  # Birthdays, anniversaries

        # Auto-greet state
        self._last_greet_date = ""
        self._owner_wake_time = "09:00"
        self._owner_sleep_time = "23:00"

        self._load_all()

    # ══════════════════════════════════════════════════════════
    # ── DATA PERSISTENCE ──
    # ══════════════════════════════════════════════════════════
    def _load_all(self):
        """Load all personality data from disk."""
        self._emotion_log = self._load_json(EMOTION_LOG, [])
        self._routines = self._load_json(ROUTINE_DB, {})
        self._preferences = self._load_json(PREFERENCES_DB, {})
        self._episodes = self._load_json(EPISODES_DB, [])
        self._knowledge_graph = self._load_json(KNOWLEDGE_GRAPH, {})
        self._important_dates = self._load_json(IMPORTANT_DATES, [])
        logger.info(f"Personality loaded: {len(self._episodes)} episodes, "
                    f"{len(self._knowledge_graph)} topics, "
                    f"{len(self._important_dates)} dates")

    def _load_json(self, path: str, default):
        try:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.debug(f"Load error {path}: {e}")
        return default

    def _save_json(self, path: str, data):
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.debug(f"Save error {path}: {e}")

    # ══════════════════════════════════════════════════════════
    # ── EMOTIONAL INTELLIGENCE ──
    # ══════════════════════════════════════════════════════════
    def detect_emotion(self, text: str) -> str:
        """
        Detect emotion from user's text input.
        Returns: 'happy', 'sad', 'frustrated', 'excited', 'tired',
                 'stressed', 'curious', 'grateful', or 'neutral'
        """
        text_lower = text.lower().strip()
        scores: Dict[str, int] = {}

        for emotion, keywords in EMOTION_PATTERNS.items():
            score = 0
            for kw in keywords:
                if kw in text_lower:
                    score += 1
                    # Boost for exact word match
                    if re.search(r'\b' + re.escape(kw) + r'\b', text_lower):
                        score += 1
            if score > 0:
                scores[emotion] = score

        if not scores:
            return "neutral"

        detected = max(scores, key=scores.get)
        self._current_emotion = detected
        self._emotion_history.append(detected)
        if len(self._emotion_history) > 20:
            self._emotion_history = self._emotion_history[-20:]

        return detected

    def log_emotion(self, emotion: str, source: str = "text"):
        """Log an emotion event with timestamp."""
        entry = {
            "emotion": emotion,
            "source": source,
            "timestamp": datetime.now().isoformat(),
            "hour": datetime.now().hour,
        }
        self._emotion_log.append(entry)
        # Keep last 500 entries
        if len(self._emotion_log) > 500:
            self._emotion_log = self._emotion_log[-500:]
        # Save periodically
        if len(self._emotion_log) % 10 == 0:
            self._save_json(EMOTION_LOG, self._emotion_log)

    def get_emotion_adapter(self, emotion: str) -> dict:
        """Get response tone adapter for an emotion."""
        return EMOTION_RESPONSES.get(emotion, {
            "tone": "natural and friendly",
            "prefix": [],
            "energy": "moderate",
        })

    def build_emotion_context(self, user_text: str) -> str:
        """
        Build emotional context string to inject into LLM prompt.
        This tells JARVIS how to adapt its response tone.
        """
        emotion = self.detect_emotion(user_text)
        self.log_emotion(emotion, "text")

        if emotion == "neutral":
            return ""

        adapter = self.get_emotion_adapter(emotion)
        context = (
            f"\n[EMOTIONAL CONTEXT] The user seems {emotion}. "
            f"Adapt your tone to be {adapter['tone']}. "
            f"Energy level: {adapter['energy']}."
        )

        if adapter.get("simplify"):
            context += " Keep response extra simple and solution-focused."

        if adapter.get("suggest") == "play_calming_music":
            context += " Consider suggesting calming music or a break."
        elif adapter.get("suggest") == "suggest_break":
            context += " Suggest the user take a short break."

        return context

    async def get_daily_emotion_summary(self) -> str:
        """Get today's emotion breakdown."""
        today = datetime.now().strftime("%Y-%m-%d")
        today_entries = [e for e in self._emotion_log
                         if e["timestamp"].startswith(today)]

        if not today_entries:
            return "Aaj ka emotion data abhi nahi hai, Boss. Baat karo toh track hoga."

        counts = Counter(e["emotion"] for e in today_entries)
        total = len(today_entries)

        emoji_map = {
            "happy": "😊", "sad": "😢", "frustrated": "😤",
            "excited": "🤩", "tired": "😴", "stressed": "😰",
            "curious": "🤔", "grateful": "🙏", "neutral": "😐",
        }

        lines = [f"📊 Aaj ka Emotion Summary ({total} interactions):"]
        for emotion, count in counts.most_common():
            pct = count / total * 100
            emoji = emoji_map.get(emotion, "🔵")
            lines.append(f"  {emoji} {emotion.title()}: {pct:.0f}% ({count}x)")

        # Overall mood
        dominant = counts.most_common(1)[0][0]
        lines.append(f"\n  Overall mood: {emoji_map.get(dominant, '🔵')} {dominant.title()}")

        # Hour-by-hour mini chart
        hour_emotions = {}
        for e in today_entries:
            h = e.get("hour", 0)
            if h not in hour_emotions:
                hour_emotions[h] = []
            hour_emotions[h].append(e["emotion"])

        if len(hour_emotions) > 2:
            lines.append("\n  Hourly mood flow:")
            for h in sorted(hour_emotions.keys()):
                dominant_h = Counter(hour_emotions[h]).most_common(1)[0][0]
                lines.append(f"    {h:02d}:00 → {emoji_map.get(dominant_h, '🔵')} {dominant_h}")

        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════
    # ── BEHAVIORAL LEARNING ──
    # ══════════════════════════════════════════════════════════
    def log_action_event(self, action: str, params: dict = None):
        """Log an action with timestamp for routine learning."""
        now = datetime.now()
        entry = {
            "action": action,
            "params": params or {},
            "timestamp": now.isoformat(),
            "hour": now.hour,
            "minute": now.minute,
            "weekday": now.strftime("%A"),
            "date": now.strftime("%Y-%m-%d"),
        }
        self._action_log.append(entry)

        # Update routine patterns
        hour_key = str(now.hour)
        if hour_key not in self._routines:
            self._routines[hour_key] = {"actions": {}, "count": 0}

        routine = self._routines[hour_key]
        routine["count"] += 1
        action_key = action
        if action_key not in routine["actions"]:
            routine["actions"][action_key] = {"count": 0, "params_examples": []}
        routine["actions"][action_key]["count"] += 1
        if len(routine["actions"][action_key]["params_examples"]) < 3:
            routine["actions"][action_key]["params_examples"].append(params or {})

        # Save periodically
        if len(self._action_log) % 20 == 0:
            self._save_json(ROUTINE_DB, self._routines)

    def predict_next_action(self) -> Optional[str]:
        """Predict what the user might want based on current time + routines."""
        hour_key = str(datetime.now().hour)
        routine = self._routines.get(hour_key)

        if not routine or routine["count"] < 5:
            return None  # Not enough data

        # Find most common action at this hour
        actions = routine["actions"]
        if not actions:
            return None

        top_action = max(actions.items(), key=lambda x: x[1]["count"])
        action_name = top_action[0]
        count = top_action[1]["count"]
        total = routine["count"]
        confidence = count / total

        if confidence < 0.3:
            return None  # Not confident enough

        params = top_action[1]["params_examples"][0] if top_action[1]["params_examples"] else {}
        param_desc = ""
        if params:
            if "app_name" in params:
                param_desc = f" ({params['app_name']})"
            elif "query" in params:
                param_desc = f" ({params['query'][:30]})"

        return (
            f"Boss, usually is time pe aap {action_name}{param_desc} karte ho "
            f"({confidence:.0%} confidence). Karoon?"
        )

    def get_routine_summary(self) -> str:
        """Get a summary of learned daily routine."""
        if not self._routines:
            return "Abhi routine learn nahi hua hai. Kuch din use karo, tab patterns samajh aayenge."

        lines = ["📅 Learned Daily Routine:"]
        for hour in sorted(self._routines.keys(), key=int):
            routine = self._routines[hour]
            if routine["count"] < 3:
                continue

            top_actions = sorted(
                routine["actions"].items(),
                key=lambda x: -x[1]["count"]
            )[:3]

            action_strs = []
            for name, data in top_actions:
                action_strs.append(f"{name} ({data['count']}x)")

            h = int(hour)
            period = "AM" if h < 12 else "PM"
            h_12 = h % 12 or 12
            lines.append(f"  {h_12:2d} {period}: {', '.join(action_strs)}")

        return "\n".join(lines) if len(lines) > 1 else "Abhi kafi data nahi hai routine ke liye."

    def should_suggest_break(self) -> Optional[str]:
        """Check if user has been working too long and suggest break."""
        if len(self._action_log) < 10:
            return None

        recent = self._action_log[-20:]
        now = datetime.now()
        # Check if active for >90 minutes straight
        first_time = datetime.fromisoformat(recent[0]["timestamp"])
        duration = (now - first_time).total_seconds() / 60

        if duration > 90:
            return (
                f"Boss, {duration:.0f} minutes se continuously kaam kar rahe ho. "
                f"5 minute ka break le lo — chai piyo, stretch karo!"
            )
        return None

    async def get_smart_greeting(self) -> str:
        """Generate context-aware greeting based on time, habits, history."""
        now = datetime.now()
        hour = now.hour
        today = now.strftime("%Y-%m-%d")

        # Avoid duplicate greetings
        if self._last_greet_date == today:
            return ""
        self._last_greet_date = today

        # Time-based greeting
        if hour < 6:
            greeting = "Itni jaldi? Dedicated ho Boss"
        elif hour < 12:
            greeting = "Good morning Boss! Aaj ka din productive banate hain"
        elif hour < 17:
            greeting = "Good afternoon Boss"
        elif hour < 21:
            greeting = "Good evening Boss"
        else:
            greeting = "Late night session, Boss? Full power"

        # Add weekday context
        weekday = now.strftime("%A")
        if weekday in ("Saturday", "Sunday"):
            greeting += ". Weekend hai, thoda chill karo bhi"
        elif weekday == "Monday":
            greeting += ". Monday morning energy!"
        elif weekday == "Friday":
            greeting += ". Friday vibes!"

        # Check for important dates today
        date_match = self._check_important_dates(now)
        if date_match:
            greeting += f". Aur haan, {date_match}"

        # Add routine prediction
        prediction = self.predict_next_action()
        if prediction:
            greeting += f"\n{prediction}"

        return greeting

    # ══════════════════════════════════════════════════════════
    # ── PREFERENCES LEARNING ──
    # ══════════════════════════════════════════════════════════
    def learn_preference(self, key: str, value: str) -> str:
        """Learn a user preference."""
        self._preferences[key] = {
            "value": value,
            "learned_at": datetime.now().isoformat(),
            "source": "explicit",
        }
        self._save_json(PREFERENCES_DB, self._preferences)
        return f"✅ Yaad rakh liya: {key} = {value}"

    def get_preference(self, key: str) -> Optional[str]:
        """Get a learned preference."""
        pref = self._preferences.get(key)
        return pref["value"] if pref else None

    async def list_preferences(self) -> str:
        """List all learned preferences."""
        if not self._preferences:
            return "Abhi koi preference learn nahi hui. Batao toh yaad rakh lunga!"

        lines = ["🧠 Learned Preferences:"]
        for key, data in self._preferences.items():
            val = data["value"] if isinstance(data, dict) else data
            lines.append(f"  • {key}: {val}")
        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════
    # ── MEMORY PALACE (Episodic Memory) ──
    # ══════════════════════════════════════════════════════════
    def save_episode(self, topic: str, content: str, importance: int = 5):
        """
        Save an important conversation/event as an episodic memory.
        importance: 1 (trivial) to 10 (critical)
        """
        episode = {
            "topic": topic,
            "content": content,
            "importance": importance,
            "timestamp": datetime.now().isoformat(),
            "date_friendly": datetime.now().strftime("%B %d, %Y at %I:%M %p"),
            "tags": self._extract_tags(content),
        }
        self._episodes.append(episode)

        # Keep last 1000 episodes
        if len(self._episodes) > 1000:
            # Keep high-importance ones + recent ones
            high_importance = [e for e in self._episodes if e.get("importance", 5) >= 7]
            recent = self._episodes[-500:]
            self._episodes = list({json.dumps(e): e for e in high_importance + recent}.values())

        self._save_json(EPISODES_DB, self._episodes)

        # Update knowledge graph
        self._update_knowledge_graph(topic, content)

        logger.info(f"Episode saved: {topic} (importance: {importance})")

    def recall_episode(self, query: str) -> str:
        """
        Recall episodes related to a query.
        Searches topics, content, and tags.
        """
        if not self._episodes:
            return "Memory palace abhi empty hai, Boss. Baat karo toh yaad rahunga."

        query_lower = query.lower()
        query_words = set(query_lower.split())
        results = []

        for episode in self._episodes:
            score = 0
            topic = episode.get("topic", "").lower()
            content = episode.get("content", "").lower()
            tags = [t.lower() for t in episode.get("tags", [])]

            # Topic match (highest weight)
            for word in query_words:
                if word in topic:
                    score += 5
                if word in content:
                    score += 2
                if word in tags:
                    score += 3

            # Exact phrase match
            if query_lower in topic:
                score += 10
            if query_lower in content:
                score += 5

            if score > 0:
                results.append((score, episode))

        if not results:
            return f"'{query}' ke baare mein kuch yaad nahi aa raha, Boss."

        # Sort by score, then by importance, then by recency
        results.sort(key=lambda x: (-x[0], -x[1].get("importance", 5)))
        top = results[:5]

        lines = [f"🏰 Memory Palace — '{query}' se related:"]
        for score, ep in top:
            date = ep.get("date_friendly", "Unknown")
            topic = ep.get("topic", "")
            content = ep.get("content", "")[:150]
            imp = "⭐" * min(ep.get("importance", 5), 5)
            lines.append(f"\n  📌 {topic} ({date})")
            lines.append(f"     {content}")
            lines.append(f"     Importance: {imp}")

        return "\n".join(lines)

    async def list_episodes(self, count: int = 10) -> str:
        """List recent episodes from memory palace."""
        if not self._episodes:
            return "Memory palace empty hai. Important baatein save karoon toh yaad rahegi."

        recent = sorted(self._episodes, key=lambda x: x.get("timestamp", ""), reverse=True)[:count]

        lines = [f"🏰 Recent Memories ({len(self._episodes)} total):"]
        for ep in recent:
            topic = ep.get("topic", "?")
            date = ep.get("date_friendly", "?")
            imp = ep.get("importance", 5)
            lines.append(f"  • [{imp}/10] {topic} — {date}")

        return "\n".join(lines)

    def _extract_tags(self, text: str) -> List[str]:
        """Extract key tags from text for indexing."""
        # Remove common words and extract meaningful ones
        stop_words = {
            "the", "is", "at", "which", "on", "a", "an", "and", "or", "but",
            "in", "with", "to", "for", "of", "that", "this", "it", "from",
            "hai", "ka", "ki", "ke", "ko", "se", "mein", "pe", "ye", "wo",
            "kya", "kaise", "kab", "kahan", "kaun", "main", "mera", "meri",
            "aap", "tum", "hum", "woh", "yeh", "ek", "do", "teen", "aur",
        }
        words = re.findall(r'\b\w{3,}\b', text.lower())
        tags = [w for w in words if w not in stop_words]
        # Return unique, most common
        return list(dict.fromkeys(tags))[:10]

    # ══════════════════════════════════════════════════════════
    # ── KNOWLEDGE GRAPH ──
    # ══════════════════════════════════════════════════════════
    def _update_knowledge_graph(self, topic: str, content: str):
        """Update knowledge graph with new topic connection."""
        topic_key = topic.lower().strip()
        if topic_key not in self._knowledge_graph:
            self._knowledge_graph[topic_key] = {
                "mentions": 0,
                "first_mentioned": datetime.now().isoformat(),
                "related_topics": [],
                "key_facts": [],
            }

        node = self._knowledge_graph[topic_key]
        node["mentions"] += 1
        node["last_mentioned"] = datetime.now().isoformat()

        # Extract key facts (short sentences)
        sentences = re.split(r'[.!?।]', content)
        for s in sentences[:3]:
            s = s.strip()
            if len(s) > 10 and s not in node["key_facts"]:
                node["key_facts"].append(s)
                if len(node["key_facts"]) > 10:
                    node["key_facts"] = node["key_facts"][-10:]

        # Save periodically
        if sum(n["mentions"] for n in self._knowledge_graph.values()) % 10 == 0:
            self._save_json(KNOWLEDGE_GRAPH, self._knowledge_graph)

    async def query_knowledge(self, topic: str) -> str:
        """Query the knowledge graph for a topic."""
        topic_key = topic.lower().strip()

        # Direct match
        if topic_key in self._knowledge_graph:
            node = self._knowledge_graph[topic_key]
            lines = [f"🧠 Knowledge: {topic}"]
            lines.append(f"  Mentioned {node['mentions']} times")
            lines.append(f"  First: {node.get('first_mentioned', '?')[:10]}")
            lines.append(f"  Last: {node.get('last_mentioned', '?')[:10]}")
            if node.get("key_facts"):
                lines.append("  Key facts:")
                for fact in node["key_facts"][:5]:
                    lines.append(f"    - {fact}")
            return "\n".join(lines)

        # Fuzzy search
        matches = []
        for key, node in self._knowledge_graph.items():
            if topic_key in key or key in topic_key:
                matches.append((key, node))

        if matches:
            lines = [f"🧠 Related topics for '{topic}':"]
            for key, node in matches[:5]:
                lines.append(f"  • {key} (mentioned {node['mentions']}x)")
            return "\n".join(lines)

        return f"'{topic}' ke baare mein knowledge graph mein kuch nahi mila."

    # ══════════════════════════════════════════════════════════
    # ── IMPORTANT DATES ──
    # ══════════════════════════════════════════════════════════
    def add_important_date(self, label: str, date_str: str,
                           recurring: bool = True) -> str:
        """Add an important date (birthday, anniversary, etc.)."""
        try:
            # Parse various date formats
            for fmt in ["%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d %B %Y",
                        "%d %b %Y", "%B %d", "%b %d", "%d/%m", "%d-%m"]:
                try:
                    dt = datetime.strptime(date_str, fmt)
                    break
                except ValueError:
                    continue
            else:
                return f"Date format samajh nahi aaya: '{date_str}'. Try dd/mm/yyyy"

            entry = {
                "label": label,
                "month": dt.month,
                "day": dt.day,
                "year": dt.year if dt.year > 1900 else None,
                "recurring": recurring,
                "created": datetime.now().isoformat(),
            }
            self._important_dates.append(entry)
            self._save_json(IMPORTANT_DATES, self._important_dates)

            return f"✅ '{label}' on {dt.strftime('%B %d')} yaad rakh liya!"

        except Exception as e:
            return f"Date save nahi ho paya: {e}"

    def _check_important_dates(self, now: datetime) -> Optional[str]:
        """Check if any important date matches today or is upcoming."""
        today_month = now.month
        today_day = now.day
        upcoming = []

        for date_entry in self._important_dates:
            m = date_entry.get("month", 0)
            d = date_entry.get("day", 0)
            label = date_entry.get("label", "")

            if m == today_month and d == today_day:
                return f"aaj {label} hai! 🎉"

            # Check upcoming (next 7 days)
            try:
                target = now.replace(month=m, day=d)
                if target < now:
                    target = target.replace(year=now.year + 1)
                days_until = (target - now).days
                if 0 < days_until <= 7:
                    upcoming.append((days_until, label))
            except ValueError:
                pass

        if upcoming:
            upcoming.sort()
            days, label = upcoming[0]
            return f"{label} {days} din mein hai!"

        return None

    async def list_important_dates(self) -> str:
        """List all saved important dates."""
        if not self._important_dates:
            return "Koi important date save nahi hai. Birthday ya anniversary batao!"

        lines = ["📅 Important Dates:"]
        for entry in self._important_dates:
            m = entry.get("month", 1)
            d = entry.get("day", 1)
            label = entry.get("label", "?")
            try:
                date_str = datetime(2000, m, d).strftime("%B %d")
            except Exception:
                date_str = f"{d}/{m}"
            recurring = "🔁" if entry.get("recurring") else "📌"
            lines.append(f"  {recurring} {label} — {date_str}")

        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════
    # ── AUTO-DETECT IMPORTANT INFO FROM CHAT ──
    # ══════════════════════════════════════════════════════════
    def auto_detect_importance(self, user_text: str, jarvis_response: str) -> bool:
        """
        Auto-detect if a conversation is important enough to save as episode.
        Returns True if saved.
        """
        text_lower = user_text.lower()

        # Detect birthday/anniversary mentions
        date_patterns = [
            r"birthday.*?(\d{1,2}[/\-]\d{1,2})",
            r"anniversary.*?(\d{1,2}[/\-]\d{1,2})",
            r"(\d{1,2}[/\-]\d{1,2}).*?birthday",
        ]
        for pattern in date_patterns:
            match = re.search(pattern, text_lower)
            if match:
                # Auto-save as important date
                if "birthday" in text_lower:
                    self.save_episode("Birthday mention", user_text, 8)
                elif "anniversary" in text_lower:
                    self.save_episode("Anniversary mention", user_text, 8)
                return True

        # Detect "remember this" type commands
        remember_triggers = [
            "yaad rakh", "remember this", "important hai", "note kar",
            "mat bhulna", "don't forget", "save this", "ye important",
        ]
        for trigger in remember_triggers:
            if trigger in text_lower:
                self.save_episode(
                    "User marked as important",
                    f"User: {user_text}\nJARVIS: {jarvis_response}",
                    importance=7,
                )
                return True

        # Detect project/work discussions (save with medium importance)
        work_keywords = [
            "project", "code", "website", "app", "design", "build",
            "create", "deploy", "error", "fix", "debug", "feature",
        ]
        work_count = sum(1 for kw in work_keywords if kw in text_lower)
        if work_count >= 2:
            self.save_episode(
                "Work discussion",
                f"User: {user_text}\nJARVIS: {jarvis_response[:200]}",
                importance=5,
            )
            return True

        return False

    # ══════════════════════════════════════════════════════════
    # ── WEEKLY/MONTHLY SUMMARIES ──
    # ══════════════════════════════════════════════════════════
    async def get_weekly_summary(self) -> str:
        """Get weekly behavioral + emotional summary."""
        now = datetime.now()
        week_ago = now - timedelta(days=7)
        week_ago_str = week_ago.isoformat()

        # Emotion summary
        week_emotions = [
            e for e in self._emotion_log
            if e.get("timestamp", "") >= week_ago_str
        ]

        lines = ["📊 Weekly Summary:"]

        if week_emotions:
            counts = Counter(e["emotion"] for e in week_emotions)
            lines.append(f"\n  Emotions ({len(week_emotions)} readings):")
            for emotion, count in counts.most_common(5):
                lines.append(f"    • {emotion}: {count}x")

        # Episode count
        week_episodes = [
            e for e in self._episodes
            if e.get("timestamp", "") >= week_ago_str
        ]
        lines.append(f"\n  Memories saved: {len(week_episodes)}")

        # Activity summary
        if self._routines:
            active_hours = len([h for h, r in self._routines.items()
                                if r.get("count", 0) > 3])
            lines.append(f"  Active hours: {active_hours}")

        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════
    # ── CONTEXT BUILDER (for LLM) ──
    # ══════════════════════════════════════════════════════════
    def build_personality_context(self, user_text: str) -> str:
        """
        Build full personality context string for LLM prompt injection.
        Combines emotion + routine + relevant memories.
        """
        parts = []

        # 1. Emotional context
        emotion_ctx = self.build_emotion_context(user_text)
        if emotion_ctx:
            parts.append(emotion_ctx)

        # 2. Relevant memories
        query_words = user_text.lower().split()
        if len(query_words) > 2:
            # Search for related memories
            for ep in self._episodes[-50:]:
                topic = ep.get("topic", "").lower()
                if any(w in topic for w in query_words if len(w) > 3):
                    parts.append(
                        f"\n[MEMORY] Related past conversation about '{ep['topic']}' "
                        f"on {ep.get('date_friendly', '?')}: {ep['content'][:100]}..."
                    )
                    break  # Only inject 1 related memory

        # 3. Important dates
        date_alert = self._check_important_dates(datetime.now())
        if date_alert:
            parts.append(f"\n[REMINDER] {date_alert}")

        return "".join(parts)
