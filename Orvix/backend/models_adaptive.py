"""
Adaptive Learning Engine – NEW models.
PATCH-ONLY: Does NOT modify any existing table.
"""
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timezone
from sqlalchemy import Column, Text, DateTime


def _utcnow():
    return datetime.now(timezone.utc)


# ──────────────────────────────────────────────
# 1. AdaptiveRoadmap  (extends the concept of Roadmap with phases)
# ──────────────────────────────────────────────
class AdaptiveRoadmap(SQLModel, table=True):
    __tablename__ = "adaptive_roadmap"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    career_goal: str
    experience_level: str = Field(default="Beginner")  # Beginner / Intermediate / Advanced
    roadmap_json: str = Field(sa_column=Column(Text))  # Full OpenAI JSON stored verbatim
    career_outcome: Optional[str] = None
    industry_alignment: Optional[str] = None
    learning_path_strategy: Optional[str] = None
    career_tag_progress: Optional[str] = None
    created_at: datetime = Field(default_factory=_utcnow, sa_column=Column(DateTime(timezone=True)))
    updated_at: datetime = Field(default_factory=_utcnow, sa_column=Column(DateTime(timezone=True)))

    phases: List["Phase"] = Relationship(back_populates="roadmap")


# ──────────────────────────────────────────────
# 2. Phase  (individual learning phase inside a roadmap)
# ──────────────────────────────────────────────
class Phase(SQLModel, table=True):
    __tablename__ = "phase"

    id: Optional[int] = Field(default=None, primary_key=True)
    roadmap_id: int = Field(foreign_key="adaptive_roadmap.id", index=True)
    name: str                           # "Phase 1: Foundations"
    order: int = Field(default=1)       # sequential ordering
    difficulty: str = Field(default="easy")  # easy / medium / hard
    topics_json: str = Field(sa_column=Column(Text))   # JSON array of topics
    skills_json: str = Field(sa_column=Column(Text))   # JSON array of skills
    estimated_duration: Optional[str] = None
    estimated_days: Optional[int] = None  # numeric days estimate
    status: str = Field(default="locked")
    completed_at: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True), nullable=True))
    created_at: datetime = Field(default_factory=_utcnow, sa_column=Column(DateTime(timezone=True)))

    roadmap: AdaptiveRoadmap = Relationship(back_populates="phases")
    tests: List["PhaseTest"] = Relationship(back_populates="phase")


# ──────────────────────────────────────────────
# 3. PhaseTest  (100-mark test instance per phase)
# ──────────────────────────────────────────────
class PhaseTest(SQLModel, table=True):
    __tablename__ = "phase_test"

    id: Optional[int] = Field(default=None, primary_key=True)
    phase_id: int = Field(foreign_key="phase.id", index=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    questions_json: str = Field(sa_column=Column(Text))  # AI-generated questions
    score: Optional[float] = None       # 0-100
    passed: Optional[bool] = None       # >= 75 → True
    attempt_number: int = Field(default=1)
    started_at: datetime = Field(default_factory=_utcnow, sa_column=Column(DateTime(timezone=True)))
    completed_at: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True), nullable=True))

    phase: Phase = Relationship(back_populates="tests")
    answer_logs: List["UserAnswerLog"] = Relationship(back_populates="test")


# ──────────────────────────────────────────────
# 4. UserAnswerLog  (individual answer for weak-area detection)
# ──────────────────────────────────────────────
class UserAnswerLog(SQLModel, table=True):
    __tablename__ = "user_answer_log"

    id: Optional[int] = Field(default=None, primary_key=True)
    test_id: int = Field(foreign_key="phase_test.id", index=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    question_index: int                 # position in the test
    question_type: str                  # mcq / definition / coding
    topic: str                          # which topic this question belongs to
    user_answer: str = Field(sa_column=Column(Text))
    correct_answer: str = Field(sa_column=Column(Text))
    is_correct: bool = Field(default=False)
    points_earned: float = Field(default=0.0)
    points_possible: float = Field(default=0.0)
    created_at: datetime = Field(default_factory=_utcnow, sa_column=Column(DateTime(timezone=True)))

    test: PhaseTest = Relationship(back_populates="answer_logs")


# ──────────────────────────────────────────────
# 5. LearningFeedback  (user self-report on topic difficulty)
# ──────────────────────────────────────────────
class LearningFeedback(SQLModel, table=True):
    __tablename__ = "learning_feedback"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    phase_id: int = Field(foreign_key="phase.id", index=True)
    topic: str
    rating: str  # easy / hard / confusing
    comment: Optional[str] = None
    created_at: datetime = Field(default_factory=_utcnow, sa_column=Column(DateTime(timezone=True)))


# ──────────────────────────────────────────────
# 6. CareerTagHistory  (snapshots of dynamic career progress tags)
# ──────────────────────────────────────────────
class CareerTagHistory(SQLModel, table=True):
    __tablename__ = "career_tag_history"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    tag: str                            # e.g. "40% Data Scientist"
    career_goal: str
    percentage: float = Field(default=0.0)
    created_at: datetime = Field(default_factory=_utcnow, sa_column=Column(DateTime(timezone=True)))


# ──────────────────────────────────────────────
# 7. AdaptiveLearningProfile  (per-user adaptive state)
# ──────────────────────────────────────────────
class AdaptiveLearningProfile(SQLModel, table=True):
    __tablename__ = "adaptive_learning_profile"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", unique=True, index=True)
    current_pace: str = Field(default="normal")     # slow / normal / fast
    current_difficulty: str = Field(default="easy")  # easy / medium / hard
    weak_topics_json: str = Field(default="[]", sa_column=Column(Text))  # JSON array
    strong_topics_json: str = Field(default="[]", sa_column=Column(Text))
    # Structured: {"python_basics": 3, "loops": 5, "recursion": 2}
    wrong_answer_patterns_json: str = Field(default="{}", sa_column=Column(Text))
    total_tests_taken: int = Field(default=0)
    average_score: float = Field(default=0.0)
    total_phases_completed: int = Field(default=0)
    last_activity_at: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True), nullable=True))
    created_at: datetime = Field(default_factory=_utcnow, sa_column=Column(DateTime(timezone=True)))
    updated_at: datetime = Field(default_factory=_utcnow, sa_column=Column(DateTime(timezone=True)))


# ──────────────────────────────────────────────
# 8. TestAttempt  (score history per phase attempt)
# ──────────────────────────────────────────────
class TestAttempt(SQLModel, table=True):
    __tablename__ = "test_attempt"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    phase_id: int = Field(foreign_key="phase.id", index=True)
    test_id: int = Field(foreign_key="phase_test.id", index=True)
    score: float = Field(default=0.0)
    passed: bool = Field(default=False)
    attempt_number: int = Field(default=1)
    created_at: datetime = Field(default_factory=_utcnow, sa_column=Column(DateTime(timezone=True)))


# ──────────────────────────────────────────────
# 9. AnalyticsEvent  (platform analytics tracking)
# ──────────────────────────────────────────────
class AnalyticsEvent(SQLModel, table=True):
    __tablename__ = "analytics_event"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    event_type: str = Field(index=True)  # roadmap_generated, phase_completed, test_failed, dropout, etc.
    event_data_json: str = Field(default="{}", sa_column=Column(Text))
    created_at: datetime = Field(default_factory=_utcnow, sa_column=Column(DateTime(timezone=True)))
