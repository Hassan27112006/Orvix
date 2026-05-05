"""
Analytics service for tracking learning events and querying platform metrics.
"""
import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlmodel import select, func, case
from sqlmodel.ext.asyncio.session import AsyncSession

from models_adaptive import (
    AnalyticsEvent,
    AdaptiveRoadmap,
    Phase,
    PhaseTest,
    UserAnswerLog,
    AdaptiveLearningProfile,
)

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for tracking and querying learning analytics."""

    # ── Event Tracking ──────────────────────────────

    @staticmethod
    async def track_event(
        session: AsyncSession,
        user_id: int,
        event_type: str,
        data: dict | None = None,
    ) -> None:
        """Record an analytics event."""
        event = AnalyticsEvent(
            user_id=user_id,
            event_type=event_type,
            event_data_json=json.dumps(data or {}),
        )
        session.add(event)
        # Caller is responsible for commit (usually happens at end of request)
        logger.info("Analytics event: user=%d type=%s", user_id, event_type)

    # ── User Progress ───────────────────────────────

    @staticmethod
    async def get_user_progress(session: AsyncSession, user_id: int) -> dict:
        """Calculate overall progress for a user across all roadmaps."""
        roadmaps = (
            await session.execute(
                select(AdaptiveRoadmap).where(AdaptiveRoadmap.user_id == user_id)
            )
        ).scalars().all()

        if not roadmaps:
            return {"overall_progress": 0.0, "roadmaps": []}

        roadmap_progress = []
        total_phases = 0
        completed_phases = 0

        for rm in roadmaps:
            phases = (
                await session.execute(
                    select(Phase).where(Phase.roadmap_id == rm.id)
                )
            ).scalars().all()

            rm_total = len(phases)
            rm_completed = sum(1 for p in phases if p.status == "completed")
            total_phases += rm_total
            completed_phases += rm_completed

            roadmap_progress.append({
                "roadmap_id": rm.id,
                "career_goal": rm.career_goal,
                "total_phases": rm_total,
                "completed_phases": rm_completed,
                "progress_pct": round((rm_completed / rm_total * 100) if rm_total > 0 else 0, 1),
            })

        overall = round((completed_phases / total_phases * 100) if total_phases > 0 else 0, 1)

        return {
            "overall_progress": overall,
            "total_phases": total_phases,
            "completed_phases": completed_phases,
            "roadmaps": roadmap_progress,
        }

    # ── Admin: Dropout Points ───────────────────────

    @staticmethod
    async def get_dropout_points(session: AsyncSession, days_inactive: int = 7) -> list[dict]:
        """
        Find phases where users stop progressing.
        A dropout = unlocked phase with no activity for N+ days.
        """
        cutoff = datetime.now(timezone.utc) - timedelta(days=days_inactive)

        # Find unlocked (not completed) phases with no recent test activity
        stmt = (
            select(Phase, AdaptiveRoadmap)
            .join(AdaptiveRoadmap, Phase.roadmap_id == AdaptiveRoadmap.id)
            .where(Phase.status == "unlocked", Phase.created_at < cutoff)
        )
        results = (await session.execute(stmt)).all()

        dropout_map: dict[str, int] = {}  # phase_name -> count
        for phase, roadmap in results:
            # Check if user has any recent test for this phase
            recent_test = (
                await session.execute(
                    select(PhaseTest).where(
                        PhaseTest.phase_id == phase.id,
                        PhaseTest.started_at > cutoff,
                    )
                )
            ).scalars().first()

            if not recent_test:
                key = f"{phase.name} ({roadmap.career_goal})"
                dropout_map[key] = dropout_map.get(key, 0) + 1

        return [
            {"phase": name, "dropout_count": count}
            for name, count in sorted(dropout_map.items(), key=lambda x: -x[1])
        ]

    # ── Admin: Hardest Topics ───────────────────────

    @staticmethod
    async def get_hardest_topics(session: AsyncSession, limit: int = 20) -> list[dict]:
        """Topics with the lowest average scores across all users."""
        stmt = (
            select(
                UserAnswerLog.topic,
                func.count(UserAnswerLog.id).label("total_answers"),
                func.sum(
                    case(
                        (UserAnswerLog.is_correct == True, 1),  # noqa: E712
                        else_=0,
                    )
                ).label("correct_count"),
                func.avg(UserAnswerLog.points_earned).label("avg_points"),
            )
            .group_by(UserAnswerLog.topic)
            .having(func.count(UserAnswerLog.id) >= 5)  # minimum sample size
            .order_by(func.avg(UserAnswerLog.points_earned).asc())
            .limit(limit)
        )

        try:
            results = (await session.execute(stmt)).all()
        except Exception as e:
            logger.error("Failed to query hardest topics: %s", e)
            return []

        return [
            {
                "topic": row.topic,
                "total_answers": row.total_answers,
                "avg_points": round(float(row.avg_points or 0), 2),
                "success_rate": round(
                    (int(row.correct_count or 0) / row.total_answers * 100)
                    if row.total_answers > 0 else 0, 1
                ),
            }
            for row in results
        ]

    # ── Admin: Platform Overview ────────────────────

    @staticmethod
    async def get_platform_overview(session: AsyncSession) -> dict:
        """High-level platform statistics."""
        from models import User

        total_users = (await session.execute(select(func.count(User.id)))).scalar() or 0
        total_roadmaps = (await session.execute(select(func.count(AdaptiveRoadmap.id)))).scalar() or 0
        total_tests = (await session.execute(select(func.count(PhaseTest.id)))).scalar() or 0

        # Average score across all completed tests
        avg_score_result = (
            await session.execute(
                select(func.avg(PhaseTest.score)).where(PhaseTest.score.isnot(None))
            )
        ).scalar()
        avg_score = round(float(avg_score_result or 0), 1)

        # Pass rate
        total_graded = (
            await session.execute(
                select(func.count(PhaseTest.id)).where(PhaseTest.passed.isnot(None))
            )
        ).scalar() or 0
        total_passed = (
            await session.execute(
                select(func.count(PhaseTest.id)).where(PhaseTest.passed == True)
            )
        ).scalar() or 0
        pass_rate = round((total_passed / total_graded * 100) if total_graded > 0 else 0, 1)

        # Active learners (last 7 days)
        week_ago = datetime.now(timezone.utc) - timedelta(days=7)
        active_learners = (
            await session.execute(
                select(func.count(AdaptiveLearningProfile.id)).where(
                    AdaptiveLearningProfile.last_activity_at > week_ago
                )
            )
        ).scalar() or 0

        return {
            "total_users": total_users,
            "total_roadmaps": total_roadmaps,
            "total_tests_taken": total_tests,
            "average_score": avg_score,
            "pass_rate": pass_rate,
            "active_learners_7d": active_learners,
        }


# Global singleton
analytics_service = AnalyticsService()
