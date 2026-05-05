"""
Pydantic response models — Frontend Contract.
Defines the exact shape of API responses for all adaptive learning endpoints.
"""
from pydantic import BaseModel
from typing import Optional


# ────────────────────────────────────────────
# Phase & Roadmap
# ────────────────────────────────────────────

class PhaseResponse(BaseModel):
    id: int
    name: str
    order: int
    difficulty: str
    status: str  # "locked" | "unlocked" | "completed"
    topics: list[str]
    skills: list[str]
    estimated_days: Optional[int] = None
    estimated_duration: Optional[str] = None


class RoadmapResponse(BaseModel):
    roadmap_id: int
    career_goal: str
    career_tag_progress: str
    total_phases: int
    phases: list[PhaseResponse]
    career_outcome: Optional[str] = None
    industry_alignment: Optional[str] = None


# ────────────────────────────────────────────
# Test & Grading
# ────────────────────────────────────────────

class QuestionResponse(BaseModel):
    """Question sent to frontend (no correct_answer)."""
    index: int
    type: str  # mcq / definition / coding
    topic: str
    question: str
    options: list[str] | None = None  # only for MCQ
    points: int | float


class TestGeneratedResponse(BaseModel):
    test_id: int
    phase_name: str
    attempt_number: int
    attempts_remaining: int
    total_marks: int
    questions: list[QuestionResponse]


class DetailedResult(BaseModel):
    index: int
    is_correct: bool
    points_earned: float
    points_possible: float
    feedback: str


class AdaptationInfo(BaseModel):
    pace: str
    difficulty: str
    recommendations: list[str]


class TestResultResponse(BaseModel):
    test_id: int
    score: float
    total_score: float
    total_possible: float
    passed: bool
    pass_threshold: int = 75
    attempts_remaining: int
    next_phase_unlocked: bool
    weak_topics: list[str]
    strong_topics: list[str]
    adaptation: AdaptationInfo
    overall_feedback: str
    detailed_results: list[DetailedResult]
    extra_practice: Optional[dict] = None  # included when user fails


# ────────────────────────────────────────────
# Progress & Career Tag
# ────────────────────────────────────────────

class AdaptiveProfileResponse(BaseModel):
    current_pace: str
    current_difficulty: str
    average_score: float
    total_tests_taken: int
    total_phases_completed: int


class PhaseProgressResponse(BaseModel):
    id: int
    name: str
    order: int
    difficulty: str
    status: str
    topics: list[str]
    skills: list[str]
    estimated_duration: Optional[str] = None
    estimated_days: Optional[int] = None
    attempts: int
    best_score: Optional[float] = None
    completed_at: Optional[str] = None


class RoadmapProgressResponse(BaseModel):
    roadmap_id: int
    career_goal: str
    experience_level: str
    total_phases: int
    completed_phases: int
    completion_percentage: float
    phases: list[PhaseProgressResponse]
    created_at: str


class UserProgressResponse(BaseModel):
    user_id: int
    roadmaps: list[RoadmapProgressResponse]
    adaptive_profile: AdaptiveProfileResponse


class CareerTagResponse(BaseModel):
    tag: str
    percentage: float


# ────────────────────────────────────────────
# Analytics
# ────────────────────────────────────────────

class DropoutPointResponse(BaseModel):
    phase: str
    dropout_count: int


class HardestTopicResponse(BaseModel):
    topic: str
    total_answers: int
    avg_points: float
    success_rate: float


class PlatformOverviewResponse(BaseModel):
    total_users: int
    total_roadmaps: int
    total_tests_taken: int
    average_score: float
    pass_rate: float
    active_learners_7d: int
