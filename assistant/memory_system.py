"""
Advanced Memory System - Provides persistent long-term and short-term memory
with knowledge graphs, decision history, and learning patterns
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class MemoryError(RuntimeError):
    """Raised when memory operations fail"""
    pass


class MemorySystem:
    """
    Multi-layered memory system:
    - Short-term: Recent conversation context (session)
    - Working: Current task context and reasoning state
    - Long-term: Persistent facts, patterns, and decisions
    - Procedural: Learned behaviors and strategies
    """

    def __init__(self, db_path: Path | str = ".assistant/memory.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
        self.short_term: List[Dict[str, Any]] = []
        self.working_context: Dict[str, Any] = {}

    def _init_db(self) -> None:
        """Initialize database schema"""
        conn = sqlite3.connect(str(self.db_path))
        c = conn.cursor()

        # Long-term facts and knowledge
        c.execute("""
            CREATE TABLE IF NOT EXISTS facts (
                id INTEGER PRIMARY KEY,
                fact TEXT NOT NULL UNIQUE,
                category TEXT,
                confidence REAL DEFAULT 0.8,
                created_at TEXT,
                last_accessed TEXT,
                access_count INTEGER DEFAULT 1
            )
        """)

        # Decision history for learning
        c.execute("""
            CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY,
                decision TEXT NOT NULL,
                context TEXT,
                outcome TEXT,
                success BOOLEAN,
                created_at TEXT,
                lesson TEXT
            )
        """)

        # Error patterns for recovery
        c.execute("""
            CREATE TABLE IF NOT EXISTS error_patterns (
                id INTEGER PRIMARY KEY,
                error_type TEXT,
                context TEXT,
                solution TEXT,
                frequency INTEGER DEFAULT 1,
                last_seen TEXT
            )
        """)

        # Interaction patterns for learning
        c.execute("""
            CREATE TABLE IF NOT EXISTS interaction_patterns (
                id INTEGER PRIMARY KEY,
                pattern_type TEXT,
                pattern_data TEXT,
                effectiveness REAL,
                created_at TEXT,
                last_used TEXT
            )
        """)

        conn.commit()
        conn.close()

    def add_fact(self, fact: str, category: str = "general", confidence: float = 0.8) -> int:
        """Add a fact to long-term memory"""
        conn = sqlite3.connect(str(self.db_path))
        c = conn.cursor()
        try:
            c.execute(
                "INSERT INTO facts (fact, category, confidence, created_at) VALUES (?, ?, ?, ?)",
                (fact, category, confidence, datetime.now().isoformat())
            )
            conn.commit()
            fact_id = c.lastrowid
            return fact_id
        except sqlite3.IntegrityError:
            # Fact already exists, increment access count
            c.execute(
                "UPDATE facts SET last_accessed = ?, access_count = access_count + 1 WHERE fact = ?",
                (datetime.now().isoformat(), fact)
            )
            conn.commit()
            return -1
        finally:
            conn.close()

    def add_decision(self, decision: str, context: str, outcome: Optional[str] = None, 
                    success: bool = True, lesson: Optional[str] = None) -> int:
        """Record a decision for future learning"""
        conn = sqlite3.connect(str(self.db_path))
        c = conn.cursor()
        c.execute(
            """INSERT INTO decisions (decision, context, outcome, success, created_at, lesson)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (decision, context, outcome, success, datetime.now().isoformat(), lesson)
        )
        conn.commit()
        decision_id = c.lastrowid
        conn.close()
        return decision_id

    def add_error_pattern(self, error_type: str, context: str, solution: str) -> None:
        """Learn from error patterns for future recovery"""
        conn = sqlite3.connect(str(self.db_path))
        c = conn.cursor()
        c.execute(
            """INSERT OR IGNORE INTO error_patterns (error_type, context, solution, last_seen)
               VALUES (?, ?, ?, ?)""",
            (error_type, context, solution, datetime.now().isoformat())
        )
        # If exists, increment frequency
        c.execute(
            """UPDATE error_patterns SET frequency = frequency + 1, last_seen = ?
               WHERE error_type = ? AND context = ?""",
            (datetime.now().isoformat(), error_type, context)
        )
        conn.commit()
        conn.close()

    def get_similar_decisions(self, context: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Find similar past decisions for pattern matching"""
        conn = sqlite3.connect(str(self.db_path))
        c = conn.cursor()
        c.execute(
            """SELECT decision, context, outcome, success, lesson FROM decisions
               WHERE context LIKE ? ORDER BY success DESC LIMIT ?""",
            (f"%{context[:20]}%", limit)
        )
        results = c.fetchall()
        conn.close()
        return [
            {"decision": r[0], "context": r[1], "outcome": r[2], "success": r[3], "lesson": r[4]}
            for r in results
        ]

    def get_error_recovery(self, error_type: str) -> Optional[Dict[str, Any]]:
        """Get most common solution for an error type"""
        conn = sqlite3.connect(str(self.db_path))
        c = conn.cursor()
        c.execute(
            """SELECT error_type, context, solution, frequency FROM error_patterns
               WHERE error_type = ? ORDER BY frequency DESC LIMIT 1""",
            (error_type,)
        )
        result = c.fetchone()
        conn.close()
        if result:
            return {"error_type": result[0], "context": result[1], "solution": result[2], "frequency": result[3]}
        return None

    def get_all_facts(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve all facts, optionally filtered by category"""
        conn = sqlite3.connect(str(self.db_path))
        c = conn.cursor()
        if category:
            c.execute("SELECT fact, category, confidence, access_count FROM facts WHERE category = ?", (category,))
        else:
            c.execute("SELECT fact, category, confidence, access_count FROM facts")
        results = c.fetchall()
        conn.close()
        return [
            {"fact": r[0], "category": r[1], "confidence": r[2], "access_count": r[3]}
            for r in results
        ]

    def add_to_short_term(self, message: Dict[str, str]) -> None:
        """Add message to short-term memory (recent context)"""
        self.short_term.append({**message, "timestamp": datetime.now().isoformat()})
        # Keep only recent messages
        if len(self.short_term) > 50:
            self.short_term = self.short_term[-50:]

    def get_short_term_context(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent short-term context"""
        return self.short_term[-limit:]

    def set_working_context(self, key: str, value: Any) -> None:
        """Set current working context (for ongoing task)"""
        self.working_context[key] = value

    def get_working_context(self, key: str, default: Any = None) -> Any:
        """Get working context value"""
        return self.working_context.get(key, default)

    def clear_working_context(self) -> None:
        """Clear working context when task is done"""
        self.working_context.clear()

    def get_knowledge_summary(self, limit: int = 20) -> str:
        """Get formatted knowledge summary for system prompt"""
        facts = self.get_all_facts()
        if not facts:
            return "No facts in memory."
        
        # Sort by access count (most used first)
        sorted_facts = sorted(facts, key=lambda x: x["access_count"], reverse=True)[:limit]
        return "\n".join(f"- [{f['category']}] {f['fact']}" for f in sorted_facts)

    def export_memory(self, path: Path | str) -> None:
        """Export all memory to JSON for backup/analysis"""
        path = Path(path)
        conn = sqlite3.connect(str(self.db_path))
        c = conn.cursor()

        export_data = {
            "facts": [],
            "decisions": [],
            "error_patterns": [],
            "short_term": self.short_term,
            "working_context": self.working_context,
        }

        c.execute("SELECT * FROM facts")
        for row in c.fetchall():
            export_data["facts"].append({
                "id": row[0], "fact": row[1], "category": row[2],
                "confidence": row[3], "created_at": row[4], "access_count": row[6]
            })

        c.execute("SELECT * FROM decisions")
        for row in c.fetchall():
            export_data["decisions"].append({
                "id": row[0], "decision": row[1], "context": row[2],
                "outcome": row[3], "success": row[4], "lesson": row[6]
            })

        c.execute("SELECT * FROM error_patterns")
        for row in c.fetchall():
            export_data["error_patterns"].append({
                "id": row[0], "error_type": row[1], "context": row[2],
                "solution": row[3], "frequency": row[4]
            })

        conn.close()

        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
