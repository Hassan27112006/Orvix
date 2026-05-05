"""
Adaptive Learning Router – Production-grade endpoints.
PATCH-ONLY: does not modify any existing router.
All endpoints require authentication.

Features:
- Rate limiting on AI endpoints
- Response caching
- Retry limits (max 3 attempts)
- Structured logging
- Analytics event tracking
- Wrong answer pattern tracking
- WebSocket progress integration
"""
import json
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from pydantic import BaseModel
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from auth import get_current_active_user
from database import get_session
from models import User
from models_adaptive import (
    AdaptiveLearningProfile,
    AdaptiveRoadmap,
    CareerTagHistory,
    LearningFeedback,
    Phase,
    PhaseTest,
    TestAttempt,
    UserAnswerLog,
)
from services.ai_engine import (
    compute_career_tag,
    generate_adaptive_roadmap,
    generate_extra_practice,
    generate_phase_test,
    generate_topic_revision,
    get_adaptation_adjustments,
    grade_test,
)
from services.rate_limit import ai_rate_limiter
from services.cache import ai_cache
from services.analytics import analytics_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["adaptive-learning"])

MAX_TEST_ATTEMPTS = 3


# ──────────────────────────────────────────────
# Request / Response schemas
# ──────────────────────────────────────────────

class RoadmapGenerateRequest(BaseModel):
    career_goal: str
    experience_level: str = "Beginner"  # Beginner / Intermediate / Advanced


class TestSubmitRequest(BaseModel):
    answers: list[dict]  # [{"index": 1, "answer": "A"}, ...]


class FeedbackRequest(BaseModel):
    phase_id: int
    topic: str
    rating: str  # easy / hard / confusing
    comment: str | None = None


# ──────────────────────────────────────────────
# Helper: get client IP
# ──────────────────────────────────────────────

def _get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


# ──────────────────────────────────────────────
# 1. POST /api/v1/roadmap/generate
# ──────────────────────────────────────────────

@router.post("/roadmap/generate")
async def generate_roadmap(
    req: RoadmapGenerateRequest,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Generate an AI-powered adaptive career roadmap (SYNCHRONOUS).
    
    Generates the roadmap inline so the response always contains valid data.
    The frontend gets an immediate result with phases included.
    """
    await ai_rate_limiter.check_limit(current_user.id, _get_client_ip(request))

    # ── Check cache first ─────────────────────────────────────
    cache_key = ai_cache.make_key("roadmap", current_user.id, req.career_goal, req.experience_level)
    cached = await ai_cache.get(cache_key)

    if cached:
        roadmap_data = cached
        logger.info("Roadmap cache hit for user %d", current_user.id)
    else:
        # ── Generate via AI (runs inline, ~10-30s) ────────────
        logger.info("Generating roadmap for user %d: %s (%s)", current_user.id, req.career_goal, req.experience_level)
        
        # Fetch user performance profile if exists
        prof = (
            await session.execute(
                select(AdaptiveLearningProfile).where(
                    AdaptiveLearningProfile.user_id == current_user.id
                )
            )
        ).scalars().first()
        perf_ctx = None
        if prof:
            perf_ctx = (
                f"Avg score: {prof.average_score}%, "
                f"Tests: {prof.total_tests_taken}, "
                f"Weak: {prof.weak_topics_json}, "
                f"Pace: {prof.current_pace}"
            )

        roadmap_data = await generate_adaptive_roadmap(
            career_goal=req.career_goal,
            experience_level=req.experience_level,
            performance_context=perf_ctx,
            user_id=current_user.id,
        )

        # Cache for 1 hour
        await ai_cache.set(cache_key, roadmap_data, 3600)

        # Ensure learning profile exists
        if not prof:
            prof = AdaptiveLearningProfile(user_id=current_user.id)
            session.add(prof)

    # ── Persist roadmap to DB ─────────────────────────────────
    career_tag = roadmap_data.get("career_tag_progress", f"0% {req.career_goal}")
    db_roadmap = AdaptiveRoadmap(
        user_id=current_user.id,
        career_goal=req.career_goal,
        experience_level=req.experience_level,
        roadmap_json=json.dumps(roadmap_data),
        career_outcome=roadmap_data.get("career_outcome"),
        industry_alignment=roadmap_data.get("industry_alignment"),
        learning_path_strategy=roadmap_data.get("learning_path_strategy"),
        career_tag_progress=career_tag,
    )
    session.add(db_roadmap)
    await session.commit()
    await session.refresh(db_roadmap)

    # ── Create Phase rows ─────────────────────────────────────
    phases_data = roadmap_data.get("phases", [])
    created_phases = []
    for i, p in enumerate(phases_data):
        phase = Phase(
            roadmap_id=db_roadmap.id,
            name=p.get("name", f"Phase {i + 1}"),
            order=i + 1,
            difficulty=p.get("difficulty", "easy"),
            topics_json=json.dumps(p.get("topics", [])),
            skills_json=json.dumps(p.get("skills", [])),
            estimated_duration=p.get("estimated_duration"),
            estimated_days=p.get("estimated_days"),
            status="unlocked" if i == 0 else "locked",
        )
        session.add(phase)
        created_phases.append(phase)
    await session.commit()

    # Refresh phases to get their IDs
    for ph in created_phases:
        await session.refresh(ph)

    # Track analytics
    await analytics_service.track_event(
        session, current_user.id, "roadmap_generated",
        {"career_goal": req.career_goal, "phase_count": len(created_phases)},
    )

    logger.info("Roadmap generated: user=%d phases=%d goal=%s", current_user.id, len(created_phases), req.career_goal)

    return {
        "status": "completed",
        "roadmap_id": db_roadmap.id,
        "career_goal": req.career_goal,
        "career_tag_progress": career_tag,
        "total_phases": len(created_phases),
        "phases": [
            {
                "id": ph.id,
                "name": ph.name,
                "order": ph.order,
                "difficulty": ph.difficulty,
                "topics": json.loads(ph.topics_json),
                "skills": json.loads(ph.skills_json),
                "estimated_duration": ph.estimated_duration,
                "estimated_days": ph.estimated_days,
                "status": ph.status,
            }
            for ph in created_phases
        ],
        "career_outcome": roadmap_data.get("career_outcome"),
        "industry_alignment": roadmap_data.get("industry_alignment"),
    }


# ──────────────────────────────────────────────
# 2. GET /api/v1/roadmap/active
# ──────────────────────────────────────────────

@router.get("/roadmap/active")
async def get_active_roadmap(
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Get the user's latest active roadmap with all phase details."""
    # Find newest roadmap
    stmt = select(AdaptiveRoadmap).where(AdaptiveRoadmap.user_id == current_user.id).order_by(AdaptiveRoadmap.id.desc())
    roadmap = (await session.execute(stmt)).scalars().first()
    
    if not roadmap:
        raise HTTPException(status_code=404, detail="No active roadmap found")

    phases = (
        await session.execute(
            select(Phase).where(Phase.roadmap_id == roadmap.id).order_by(Phase.order)
        )
    ).scalars().all()

    phase_list = []
    for ph in phases:
        tests = (
            await session.execute(
                select(PhaseTest).where(
                    PhaseTest.phase_id == ph.id, PhaseTest.user_id == current_user.id
                ).order_by(PhaseTest.started_at.desc())
            )
        ).scalars().all()
        best_score = max((t.score for t in tests if t.score is not None), default=None)

        phase_list.append({
            "id": ph.id,
            "name": ph.name,
            "order": ph.order,
            "difficulty": ph.difficulty,
            "status": ph.status,
            "topics": json.loads(ph.topics_json) if ph.topics_json else [],
            "skills": json.loads(ph.skills_json) if ph.skills_json else [],
            "estimated_duration": ph.estimated_duration,
            "estimated_days": ph.estimated_days,
            "attempts": len(tests),
            "best_score": best_score,
            "completed_at": ph.completed_at.isoformat() if ph.completed_at else None,
        })

    return {
        "roadmap_id": roadmap.id,
        "career_goal": roadmap.career_goal,
        "experience_level": roadmap.experience_level,
        "career_tag_progress": roadmap.career_tag_progress,
        "career_outcome": roadmap.career_outcome,
        "industry_alignment": roadmap.industry_alignment,
        "phases": phase_list,
        "created_at": roadmap.created_at.isoformat(),
    }

# ──────────────────────────────────────────────
# 2.5 GET /api/v1/roadmap/{roadmap_id}
# ──────────────────────────────────────────────

@router.get("/roadmap/{roadmap_id}")
async def get_roadmap(
    roadmap_id: int,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Get a single roadmap with all phase details."""
    roadmap = await session.get(AdaptiveRoadmap, roadmap_id)
    if not roadmap or roadmap.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Roadmap not found")

    phases = (
        await session.execute(
            select(Phase).where(Phase.roadmap_id == roadmap.id).order_by(Phase.order)
        )
    ).scalars().all()

    phase_list = []
    for ph in phases:
        tests = (
            await session.execute(
                select(PhaseTest).where(
                    PhaseTest.phase_id == ph.id, PhaseTest.user_id == current_user.id
                ).order_by(PhaseTest.started_at.desc())
            )
        ).scalars().all()
        best_score = max((t.score for t in tests if t.score is not None), default=None)

        phase_list.append({
            "id": ph.id,
            "name": ph.name,
            "order": ph.order,
            "difficulty": ph.difficulty,
            "status": ph.status,
            "topics": json.loads(ph.topics_json) if ph.topics_json else [],
            "skills": json.loads(ph.skills_json) if ph.skills_json else [],
            "estimated_duration": ph.estimated_duration,
            "estimated_days": ph.estimated_days,
            "attempts": len(tests),
            "best_score": best_score,
            "completed_at": ph.completed_at.isoformat() if ph.completed_at else None,
        })

    return {
        "roadmap_id": roadmap.id,
        "career_goal": roadmap.career_goal,
        "experience_level": roadmap.experience_level,
        "career_tag_progress": roadmap.career_tag_progress,
        "career_outcome": roadmap.career_outcome,
        "industry_alignment": roadmap.industry_alignment,
        "phases": phase_list,
        "created_at": roadmap.created_at.isoformat(),
    }


# ──────────────────────────────────────────────
# 3. GET /api/v1/roadmap/adaptive-status
# ──────────────────────────────────────────────

@router.get("/roadmap/adaptive-status")
async def adaptive_status(
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Get user's current adaptive learning status."""

    profile = (
        await session.execute(
            select(AdaptiveLearningProfile).where(
                AdaptiveLearningProfile.user_id == current_user.id
            )
        )
    ).scalars().first()

    if not profile:
        return {
            "status": "no_profile",
            "message": "Generate a roadmap first to start adaptive learning.",
        }

    weak = json.loads(profile.weak_topics_json) if profile.weak_topics_json else []
    strong = json.loads(profile.strong_topics_json) if profile.strong_topics_json else []
    patterns = json.loads(profile.wrong_answer_patterns_json) if profile.wrong_answer_patterns_json else {}

    adjustments = get_adaptation_adjustments(
        average_score=profile.average_score,
        total_tests=profile.total_tests_taken,
        weak_topics=weak,
        wrong_answer_patterns=patterns,
    )

    return {
        "current_pace": profile.current_pace,
        "current_difficulty": profile.current_difficulty,
        "average_score": profile.average_score,
        "total_tests_taken": profile.total_tests_taken,
        "total_phases_completed": profile.total_phases_completed,
        "weak_topics": weak,
        "strong_topics": strong,
        "wrong_answer_patterns": patterns,
        "adaptation": adjustments,
        "last_activity": profile.last_activity_at.isoformat() if profile.last_activity_at else None,
    }


# ──────────────────────────────────────────────
# 3.1 GET /api/v1/insights  (consolidated)
# ──────────────────────────────────────────────

@router.get("/insights")
async def get_insights(
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Consolidated insights endpoint with career, progress, tests, strengths/weaknesses."""

    # Latest active roadmap
    roadmap = (
        await session.execute(
            select(AdaptiveRoadmap)
            .where(AdaptiveRoadmap.user_id == current_user.id, AdaptiveRoadmap.is_active == True)
            .order_by(AdaptiveRoadmap.created_at.desc())
        )
    ).scalars().first()

    if not roadmap:
        return {"status": "no_roadmap", "message": "Generate a roadmap first."}

    # Phases
    phases = (
        await session.execute(
            select(Phase).where(Phase.roadmap_id == roadmap.id).order_by(Phase.order)
        )
    ).scalars().all()

    total_phases = len(phases)
    completed_phases = [p for p in phases if p.status == "completed"]
    current_phase = next((p for p in phases if p.status in ("unlocked", "in_progress")), None)
    progress_pct = round((len(completed_phases) / total_phases) * 100, 1) if total_phases else 0

    # Tests
    tests = (
        await session.execute(
            select(PhaseTest).where(PhaseTest.user_id == current_user.id).order_by(PhaseTest.started_at.desc())
        )
    ).scalars().all()

    scores = [t.score for t in tests if t.score is not None]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 0

    # Adaptive profile
    profile = (
        await session.execute(
            select(AdaptiveLearningProfile).where(
                AdaptiveLearningProfile.user_id == current_user.id
            )
        )
    ).scalars().first()

    weak = json.loads(profile.weak_topics_json) if profile and profile.weak_topics_json else []
    strong = json.loads(profile.strong_topics_json) if profile and profile.strong_topics_json else []

    # Phase progress list
    phase_progress = []
    for p in phases:
        p_tests = [t for t in tests if t.phase_id == p.id]
        p_scores = [t.score for t in p_tests if t.score is not None]
        phase_progress.append({
            "id": p.id,
            "name": p.name,
            "order": p.order,
            "status": p.status,
            "difficulty": p.difficulty,
            "topics": json.loads(p.topics_json) if p.topics_json else [],
            "attempts": len(p_tests),
            "best_score": max(p_scores) if p_scores else None,
        })

    return {
        "career_goal": roadmap.career_goal,
        "experience_level": roadmap.experience_level,
        "current_phase": {
            "id": current_phase.id,
            "name": current_phase.name,
            "order": current_phase.order,
        } if current_phase else None,
        "progress_percentage": progress_pct,
        "test_summary": {
            "total_tests": len(tests),
            "average_score": avg_score,
            "highest_score": max(scores) if scores else None,
            "lowest_score": min(scores) if scores else None,
        },
        "learning_summary": {
            "total_phases": total_phases,
            "completed_phases": len(completed_phases),
            "current_pace": profile.current_pace if profile else "normal",
            "current_difficulty": profile.current_difficulty if profile else "medium",
        },
        "strengths": strong,
        "weaknesses": weak,
        "phase_progress": phase_progress,
    }


# ──────────────────────────────────────────────
# 3.5 GET /api/v1/phase/{phase_id}
# ──────────────────────────────────────────────

@router.get("/phase/{phase_id}")
async def get_phase_detail(
    phase_id: int,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Get a single phase with its details, topics, skills, and test history."""
    phase = await session.get(Phase, phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    # Verify ownership via roadmap
    roadmap = await session.get(AdaptiveRoadmap, phase.roadmap_id)
    if not roadmap or roadmap.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your roadmap")

    # Get test history for this phase
    tests = (
        await session.execute(
            select(PhaseTest).where(
                PhaseTest.phase_id == phase_id,
                PhaseTest.user_id == current_user.id,
            ).order_by(PhaseTest.started_at.desc())
        )
    ).scalars().all()

    best_score = max((t.score for t in tests if t.score is not None), default=None)

    return {
        "id": phase.id,
        "name": phase.name,
        "order": phase.order,
        "difficulty": phase.difficulty,
        "status": phase.status,
        "topics": json.loads(phase.topics_json) if phase.topics_json else [],
        "skills": json.loads(phase.skills_json) if phase.skills_json else [],
        "estimated_duration": phase.estimated_duration,
        "estimated_days": phase.estimated_days,
        "attempts": len(tests),
        "best_score": best_score,
        "completed_at": phase.completed_at.isoformat() if phase.completed_at else None,
        "roadmap_id": phase.roadmap_id,
        "career_goal": roadmap.career_goal,
    }


# ──────────────────────────────────────────────
# 4. POST /api/v1/phase/{id}/complete
# ──────────────────────────────────────────────

@router.post("/phase/{phase_id}/complete")
async def complete_phase(
    phase_id: int,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """User marks a phase as learned → system generates a test."""
    # Rate limit
    await ai_rate_limiter.check_limit(current_user.id, _get_client_ip(request))

    phase = await session.get(Phase, phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    # Verify ownership via roadmap
    roadmap = await session.get(AdaptiveRoadmap, phase.roadmap_id)
    if not roadmap or roadmap.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your roadmap")

    if phase.status == "locked":
        raise HTTPException(status_code=400, detail="Phase is still locked. Complete previous phases first.")

    # Check attempt limit
    prev_tests = (
        await session.execute(
            select(PhaseTest).where(
                PhaseTest.phase_id == phase_id,
                PhaseTest.user_id == current_user.id,
            )
        )
    ).scalars().all()
    attempt = len(prev_tests) + 1

    if attempt > MAX_TEST_ATTEMPTS:
        raise HTTPException(
            status_code=400,
            detail={
                "error": f"Maximum {MAX_TEST_ATTEMPTS} attempts reached for this phase",
                "message": "Review the topics using /phase/{id}/review and try /phase/{id}/retry if available",
                "attempts_used": len(prev_tests),
                "max_attempts": MAX_TEST_ATTEMPTS,
            },
        )

    # Check cache for test
    cache_key = ai_cache.make_key("test", phase_id, attempt)
    cached_test = await ai_cache.get(cache_key)

    if cached_test:
        test_data = cached_test
    else:
        # Generate test via AI
        topics = json.loads(phase.topics_json) if phase.topics_json else []
        test_data = await generate_phase_test(
            topics=topics,
            difficulty=phase.difficulty,
            career_goal=roadmap.career_goal,
            user_id=current_user.id,
        )
        # Validate AI returned proper data
        if not test_data or "error" in test_data:
            logger.error("AI test generation failed: %s", test_data)
            raise HTTPException(status_code=502, detail="AI failed to generate test questions. Please try again.")
        await ai_cache.set(cache_key, test_data, ttl_seconds=1800)  # 30 min

    db_test = PhaseTest(
        phase_id=phase_id,
        user_id=current_user.id,
        questions_json=json.dumps(test_data.get("questions", [])),
        attempt_number=attempt,
    )
    session.add(db_test)
    await session.commit()
    await session.refresh(db_test)

    # Return questions WITHOUT correct answers and explanations
    safe_questions = []
    for q in test_data.get("questions", []):
        sq = {k: v for k, v in q.items() if k not in ("correct_answer", "explanation")}
        safe_questions.append(sq)

    logger.info(
        "Test generated: user=%d phase=%d attempt=%d",
        current_user.id, phase_id, attempt,
    )

    return {
        "test_id": db_test.id,
        "phase_name": phase.name,
        "attempt_number": attempt,
        "attempts_remaining": MAX_TEST_ATTEMPTS - attempt,
        "total_marks": test_data.get("total_marks", 100),
        "questions": safe_questions,
    }


# ──────────────────────────────────────────────
# 5. POST /api/v1/phase/{id}/test
# ──────────────────────────────────────────────

@router.post("/phase/{phase_id}/test")
async def submit_test(
    phase_id: int,
    req: TestSubmitRequest,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Submit test answers → auto-grade → unlock next phase if >= 75%."""
    # Rate limit
    await ai_rate_limiter.check_limit(current_user.id, _get_client_ip(request))

    # Find the latest ungraded test for this phase
    stmt = (
        select(PhaseTest)
        .where(
            PhaseTest.phase_id == phase_id,
            PhaseTest.user_id == current_user.id,
            PhaseTest.score.is_(None),
        )
        .order_by(PhaseTest.started_at.desc())
        .limit(1)
    )
    db_test = (await session.execute(stmt)).scalars().first()
    if not db_test:
        raise HTTPException(status_code=404, detail="No pending test found for this phase. Complete the phase first.")

    questions = json.loads(db_test.questions_json)

    # Grade
    grade_result = await grade_test(
        questions=questions, answers=req.answers, user_id=current_user.id
    )

    total_score = grade_result.get("total_score", 0)
    total_possible = grade_result.get("total_possible", 100)
    score_pct = (total_score / total_possible * 100) if total_possible > 0 else 0
    passed = score_pct >= 75

    # Update test record
    now = datetime.now(timezone.utc)
    db_test.score = round(score_pct, 1)
    db_test.passed = passed
    db_test.completed_at = now
    session.add(db_test)

    # Save TestAttempt record for score history
    test_attempt = TestAttempt(
        user_id=current_user.id,
        phase_id=phase_id,
        test_id=db_test.id,
        score=round(score_pct, 1),
        passed=passed,
        attempt_number=db_test.attempt_number,
    )
    session.add(test_attempt)

    # Save individual answer logs
    for r in grade_result.get("results", []):
        q = next((q for q in questions if q["index"] == r["index"]), {})
        user_ans = next((a.get("answer", "") for a in req.answers if a.get("index") == r["index"]), "")
        log = UserAnswerLog(
            test_id=db_test.id,
            user_id=current_user.id,
            question_index=r["index"],
            question_type=q.get("type", "unknown"),
            topic=q.get("topic", "unknown"),
            user_answer=str(user_ans),
            correct_answer=q.get("correct_answer", ""),
            is_correct=r.get("is_correct", False),
            points_earned=r.get("points_earned", 0),
            points_possible=r.get("points_possible", 0),
        )
        session.add(log)

    # Update adaptive profile
    profile = (
        await session.execute(
            select(AdaptiveLearningProfile).where(
                AdaptiveLearningProfile.user_id == current_user.id
            )
        )
    ).scalars().first()

    if not profile:
        profile = AdaptiveLearningProfile(user_id=current_user.id)
        session.add(profile)

    profile.total_tests_taken += 1
    # Running average
    profile.average_score = round(
        ((profile.average_score * (profile.total_tests_taken - 1)) + score_pct)
        / profile.total_tests_taken,
        1,
    )
    profile.last_activity_at = now
    profile.updated_at = now

    # Update weak/strong topics
    weak = grade_result.get("weak_topics", [])
    strong = grade_result.get("strong_topics", [])
    existing_weak = json.loads(profile.weak_topics_json) if profile.weak_topics_json else []
    existing_strong = json.loads(profile.strong_topics_json) if profile.strong_topics_json else []
    profile.weak_topics_json = json.dumps(list(set(existing_weak + weak)))
    # Remove mastered topics from weak list
    profile.strong_topics_json = json.dumps(list(set(existing_strong + strong)))

    # Update wrong answer patterns (structured dict)
    patterns = json.loads(profile.wrong_answer_patterns_json) if profile.wrong_answer_patterns_json else {}
    for r in grade_result.get("results", []):
        if not r.get("is_correct", False):
            q = next((q for q in questions if q["index"] == r["index"]), {})
            topic = q.get("topic", "unknown")
            patterns[topic] = patterns.get(topic, 0) + 1
    profile.wrong_answer_patterns_json = json.dumps(patterns)

    # Count failures for this phase
    all_phase_tests = (
        await session.execute(
            select(PhaseTest).where(
                PhaseTest.phase_id == phase_id,
                PhaseTest.user_id == current_user.id,
                PhaseTest.passed == False,
            )
        )
    ).scalars().all()
    failure_count = len(all_phase_tests) + (0 if passed else 1)

    # Calculate overall success rate
    all_user_tests = (
        await session.execute(
            select(PhaseTest).where(
                PhaseTest.user_id == current_user.id,
                PhaseTest.passed.isnot(None),
            )
        )
    ).scalars().all()
    total_graded = len(all_user_tests)
    total_passed_count = sum(1 for t in all_user_tests if t.passed)
    success_rate = (total_passed_count / total_graded * 100) if total_graded > 0 else 0

    # Adapt difficulty
    adjustments = get_adaptation_adjustments(
        average_score=profile.average_score,
        total_tests=profile.total_tests_taken,
        weak_topics=json.loads(profile.weak_topics_json),
        wrong_answer_patterns=patterns,
        failure_count=failure_count,
        success_rate=success_rate,
    )
    profile.current_pace = adjustments["pace"]
    profile.current_difficulty = adjustments["difficulty"]
    session.add(profile)

    # If passed → mark phase completed + unlock next
    phase = await session.get(Phase, phase_id)
    next_phase_unlocked = False
    if passed and phase:
        phase.status = "completed"
        phase.completed_at = now
        session.add(phase)
        profile.total_phases_completed += 1

        # Unlock next phase
        next_stmt = (
            select(Phase)
            .where(
                Phase.roadmap_id == phase.roadmap_id,
                Phase.order == phase.order + 1,
            )
        )
        next_phase = (await session.execute(next_stmt)).scalars().first()
        if next_phase and next_phase.status == "locked":
            next_phase.status = "unlocked"
            session.add(next_phase)
            next_phase_unlocked = True

        # Track analytics
        await analytics_service.track_event(
            session, current_user.id, "phase_completed",
            {"phase_id": phase_id, "score": round(score_pct, 1), "attempt": db_test.attempt_number},
        )
        logger.info("Phase completed: user=%d phase=%d score=%.1f", current_user.id, phase_id, score_pct)
    else:
        await analytics_service.track_event(
            session, current_user.id, "test_failed",
            {"phase_id": phase_id, "score": round(score_pct, 1), "attempt": db_test.attempt_number},
        )
        logger.info("Test failed: user=%d phase=%d score=%.1f", current_user.id, phase_id, score_pct)

    await session.commit()

    # Calculate remaining attempts
    total_attempts = (
        await session.execute(
            select(PhaseTest).where(
                PhaseTest.phase_id == phase_id,
                PhaseTest.user_id == current_user.id,
            )
        )
    ).scalars().all()
    attempts_remaining = max(0, MAX_TEST_ATTEMPTS - len(total_attempts))

    # Build response
    response_data = {
        "test_id": db_test.id,
        "score": round(score_pct, 1),
        "total_score": total_score,
        "total_possible": total_possible,
        "passed": passed,
        "pass_threshold": 75,
        "attempts_remaining": attempts_remaining,
        "next_phase_unlocked": next_phase_unlocked,
        "weak_topics": weak,
        "strong_topics": strong,
        "adaptation": adjustments,
        "overall_feedback": grade_result.get("overall_feedback", ""),
        "detailed_results": grade_result.get("results", []),
    }

    # If failed: note extra practice is available via /phase/{id}/review endpoint
    if not passed and weak:
        response_data["extra_practice_available"] = True
        response_data["extra_practice_hint"] = "Use the Review endpoint or revisit the phase to get tailored practice material."

    return response_data


# ──────────────────────────────────────────────
# 6. POST /api/v1/phase/{id}/retry
# ──────────────────────────────────────────────

@router.post("/phase/{phase_id}/retry")
async def retry_phase_test(
    phase_id: int,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Re-generate test for a failed phase attempt (max 3 attempts)."""
    await ai_rate_limiter.check_limit(current_user.id, _get_client_ip(request))

    phase = await session.get(Phase, phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    roadmap = await session.get(AdaptiveRoadmap, phase.roadmap_id)
    if not roadmap or roadmap.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your roadmap")

    if phase.status == "completed":
        raise HTTPException(status_code=400, detail="Phase already completed")

    if phase.status == "locked":
        raise HTTPException(status_code=400, detail="Phase is still locked")

    # Check attempt count
    prev_tests = (
        await session.execute(
            select(PhaseTest).where(
                PhaseTest.phase_id == phase_id,
                PhaseTest.user_id == current_user.id,
            )
        )
    ).scalars().all()

    if len(prev_tests) >= MAX_TEST_ATTEMPTS:
        raise HTTPException(
            status_code=400,
            detail={
                "error": f"Maximum {MAX_TEST_ATTEMPTS} attempts reached",
                "message": "Use /phase/{id}/review to study the material",
                "attempts_used": len(prev_tests),
            },
        )

    # Invalidate cached test so a fresh one is generated
    next_attempt = len(prev_tests) + 1
    cache_key = ai_cache.make_key("test", phase_id, next_attempt)
    await ai_cache.invalidate(cache_key)

    # Generate new test
    topics = json.loads(phase.topics_json) if phase.topics_json else []
    test_data = await generate_phase_test(
        topics=topics,
        difficulty=phase.difficulty,
        career_goal=roadmap.career_goal,
        user_id=current_user.id,
    )

    db_test = PhaseTest(
        phase_id=phase_id,
        user_id=current_user.id,
        questions_json=json.dumps(test_data.get("questions", [])),
        attempt_number=next_attempt,
    )
    session.add(db_test)
    await session.commit()
    await session.refresh(db_test)

    # Strip answers
    safe_questions = []
    for q in test_data.get("questions", []):
        sq = {k: v for k, v in q.items() if k not in ("correct_answer", "explanation")}
        safe_questions.append(sq)

    logger.info("Test retry: user=%d phase=%d attempt=%d", current_user.id, phase_id, next_attempt)

    return {
        "test_id": db_test.id,
        "phase_name": phase.name,
        "attempt_number": next_attempt,
        "attempts_remaining": MAX_TEST_ATTEMPTS - next_attempt,
        "total_marks": test_data.get("total_marks", 100),
        "questions": safe_questions,
    }


# ──────────────────────────────────────────────
# 7. GET /api/v1/phase/{id}/review
# ──────────────────────────────────────────────

@router.get("/phase/{phase_id}/review")
async def review_phase(
    phase_id: int,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Generate AI revision material for a phase's topics."""
    await ai_rate_limiter.check_limit(current_user.id, _get_client_ip(request))

    phase = await session.get(Phase, phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    roadmap = await session.get(AdaptiveRoadmap, phase.roadmap_id)
    if not roadmap or roadmap.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your roadmap")

    # Check cache
    cache_key = ai_cache.make_key("review", phase_id, current_user.id)
    cached = await ai_cache.get(cache_key)
    if cached:
        return cached

    topics = json.loads(phase.topics_json) if phase.topics_json else []
    revision = await generate_topic_revision(
        topics=topics,
        difficulty=phase.difficulty,
        career_goal=roadmap.career_goal,
    )

    response = {
        "phase_id": phase_id,
        "phase_name": phase.name,
        "difficulty": phase.difficulty,
        "revision": revision,
    }

    await ai_cache.set(cache_key, response, ttl_seconds=7200)  # 2 hours
    return response


# ──────────────────────────────────────────────
# 8. GET /api/v1/user/progress
# ──────────────────────────────────────────────

@router.get("/user/progress")
async def user_progress(
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Full progress dashboard data."""

    # Get all user's roadmaps
    roadmaps = (
        await session.execute(
            select(AdaptiveRoadmap)
            .where(AdaptiveRoadmap.user_id == current_user.id)
            .order_by(AdaptiveRoadmap.created_at.desc())
        )
    ).scalars().all()

    progress_data = []
    for rm in roadmaps:
        phases = (
            await session.execute(
                select(Phase)
                .where(Phase.roadmap_id == rm.id)
                .order_by(Phase.order)
            )
        ).scalars().all()

        phase_list = []
        for ph in phases:
            tests = (
                await session.execute(
                    select(PhaseTest)
                    .where(PhaseTest.phase_id == ph.id, PhaseTest.user_id == current_user.id)
                    .order_by(PhaseTest.started_at.desc())
                )
            ).scalars().all()

            best_score = max((t.score for t in tests if t.score is not None), default=None)

            phase_list.append({
                "id": ph.id,
                "name": ph.name,
                "order": ph.order,
                "difficulty": ph.difficulty,
                "status": ph.status,
                "topics": json.loads(ph.topics_json) if ph.topics_json else [],
                "skills": json.loads(ph.skills_json) if ph.skills_json else [],
                "estimated_duration": ph.estimated_duration,
                "estimated_days": ph.estimated_days,
                "attempts": len(tests),
                "best_score": best_score,
                "completed_at": ph.completed_at.isoformat() if ph.completed_at else None,
            })

        total = len(phases)
        completed = sum(1 for p in phases if p.status == "completed")

        progress_data.append({
            "roadmap_id": rm.id,
            "career_goal": rm.career_goal,
            "experience_level": rm.experience_level,
            "career_tag_progress": rm.career_tag_progress,
            "total_phases": total,
            "completed_phases": completed,
            "completion_percentage": round((completed / total * 100) if total > 0 else 0, 1),
            "phases": phase_list,
            "created_at": rm.created_at.isoformat(),
        })

    # Adaptive profile summary
    profile = (
        await session.execute(
            select(AdaptiveLearningProfile).where(
                AdaptiveLearningProfile.user_id == current_user.id
            )
        )
    ).scalars().first()

    return {
        "user_id": current_user.id,
        "roadmaps": progress_data,
        "adaptive_profile": {
            "current_pace": profile.current_pace if profile else "normal",
            "current_difficulty": profile.current_difficulty if profile else "easy",
            "average_score": profile.average_score if profile else 0,
            "total_tests_taken": profile.total_tests_taken if profile else 0,
            "total_phases_completed": profile.total_phases_completed if profile else 0,
        },
    }


# ──────────────────────────────────────────────
# 9. GET /api/v1/user/career-tag
# ──────────────────────────────────────────────

@router.get("/user/career-tag")
async def career_tag(
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Dynamic career progress tag based on completed phases and scores."""

    roadmaps = (
        await session.execute(
            select(AdaptiveRoadmap).where(AdaptiveRoadmap.user_id == current_user.id)
        )
    ).scalars().all()

    if not roadmaps:
        return {"tags": [], "message": "Generate a roadmap to start tracking career progress."}

    profile = (
        await session.execute(
            select(AdaptiveLearningProfile).where(
                AdaptiveLearningProfile.user_id == current_user.id
            )
        )
    ).scalars().first()

    avg_score = profile.average_score if profile else 0
    tags = []

    for rm in roadmaps:
        phases = (
            await session.execute(
                select(Phase).where(Phase.roadmap_id == rm.id)
            )
        ).scalars().all()

        total = len(phases)
        completed = sum(1 for p in phases if p.status == "completed")

        tag_data = compute_career_tag(
            career_goal=rm.career_goal,
            total_phases=total,
            completed_phases=completed,
            average_score=avg_score,
        )

        # Persist snapshot
        history = CareerTagHistory(
            user_id=current_user.id,
            tag=tag_data["tag"],
            career_goal=rm.career_goal,
            percentage=tag_data["percentage"],
        )
        session.add(history)
        tags.append(tag_data)

    await session.commit()

    return {"tags": tags}


# ──────────────────────────────────────────────
# 10. POST /api/v1/learning/feedback
# ──────────────────────────────────────────────

@router.post("/learning/feedback")
async def submit_feedback(
    req: FeedbackRequest,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Submit learning feedback (easy / hard / confusing) for a topic."""

    # Validate phase exists and belongs to user
    phase = await session.get(Phase, req.phase_id)
    if not phase:
        raise HTTPException(status_code=404, detail="Phase not found")

    roadmap = await session.get(AdaptiveRoadmap, phase.roadmap_id)
    if not roadmap or roadmap.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your roadmap")

    if req.rating not in ("easy", "hard", "confusing"):
        raise HTTPException(status_code=400, detail="Rating must be: easy, hard, or confusing")

    fb = LearningFeedback(
        user_id=current_user.id,
        phase_id=req.phase_id,
        topic=req.topic,
        rating=req.rating,
        comment=req.comment,
    )
    session.add(fb)

    # If hard/confusing → add to weak topics in profile
    if req.rating in ("hard", "confusing"):
        profile = (
            await session.execute(
                select(AdaptiveLearningProfile).where(
                    AdaptiveLearningProfile.user_id == current_user.id
                )
            )
        ).scalars().first()

        if profile:
            weak = json.loads(profile.weak_topics_json) if profile.weak_topics_json else []
            if req.topic not in weak:
                weak.append(req.topic)
                profile.weak_topics_json = json.dumps(weak)
                session.add(profile)

    await session.commit()

    return {"message": "Feedback submitted successfully", "topic": req.topic, "rating": req.rating}
