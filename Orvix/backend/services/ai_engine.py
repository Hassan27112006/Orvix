"""
AI Adaptive Engine – Core service layer.
Handles Ollama/Mistral calls, test generation, grading, adaptive difficulty logic,
prompt injection protection, and WebSocket progress events.
"""
import re
import json
import logging
from typing import Optional

from services.ai import get_ai_provider

logger = logging.getLogger(__name__)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 0.  PROMPT INJECTION PROTECTION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_DANGEROUS_PATTERNS = [
    r"ignore\s+(all\s+)?previous",
    r"disregard\s+(all\s+)?previous",
    r"forget\s+(all\s+)?previous",
    r"you\s+are\s+now",
    r"new\s+instructions?:",
    r"system\s*:",
    r"assistant\s*:",
    r"\bact\s+as\b",
    r"\bpretend\s+to\s+be\b",
    r"\brole\s*play\b",
]
_INJECTION_RE = re.compile("|".join(_DANGEROUS_PATTERNS), re.IGNORECASE)


def sanitize_ai_input(text: str, max_length: int = 500) -> str:
    """Strip prompt-injection patterns and truncate user input."""
    cleaned = _INJECTION_RE.sub("", text)
    cleaned = cleaned.strip()
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length]
    return cleaned


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1.  ROADMAP GENERATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROADMAP_SYSTEM_PROMPT = """You are an expert AI learning system. You generate structured adaptive career roadmaps. You break learning into phases, estimate difficulty, generate progression tags, and ensure learning is practical and skill-based. You adapt to user level and optimize for mastery, not speed. Always return valid JSON.

You must:
- break learning into structured phases (exactly 3 concise phases)
- keep topics limited to 3-4 key bullet points per phase to minimize output length
- ensure logical progression of skills
- adapt difficulty based on user level
- ensure real-world industry relevance
- optimize for skill mastery and employability
- calculate a career_tag_progress showing estimated % towards goal

INPUT YOU WILL RECEIVE:
- career_goal (e.g. AI Engineer, Data Scientist, Backend Developer)
- experience_level (Beginner / Intermediate / Advanced)
- optional user performance data (if available)

OUTPUT FORMAT (STRICT JSON):
{
  "career_goal": "...",
  "career_tag_progress": "30% AI Engineer",
  "phases": [
    {
      "name": "Phase 1: ...",
      "difficulty": "easy | medium | hard",
      "topics": ["..."],
      "skills": ["..."],
      "estimated_days": 10,
      "estimated_duration": "2-3 weeks"
    }
  ],
  "career_outcome": "...",
  "industry_alignment": "...",
  "learning_path_strategy": "...",
  "prerequisites": []
}

RULES:
- Be precise and structured
- Avoid vague topics
- Ensure real industry relevance
- Keep progression logical
- Optimize for employability
- Focus on practical skills
- Include estimated_days as integer for each phase
- Include career_tag_progress as "X% Career Goal" format
- Return ONLY valid JSON, no markdown fences"""


async def generate_adaptive_roadmap(
    career_goal: str,
    experience_level: str,
    performance_context: Optional[str] = None,
    user_id: Optional[int] = None,
    is_premium: bool = False,
) -> dict:
    """Call Ollama/Mistral to generate a structured adaptive roadmap."""
    safe_goal = sanitize_ai_input(career_goal)
    safe_level = sanitize_ai_input(experience_level, max_length=50)

    user_msg = f"Goal: {safe_goal}, Level: {safe_level}"
    if performance_context:
        user_msg += f"\n\nUser performance data:\n{performance_context}"

    from services.cache import ai_cache
    cache_key = f"roadmap:{safe_goal.lower().replace(' ', '_')}:{safe_level.lower()}"
    
    cached = await ai_cache.get(cache_key)
    if cached:
        logger.info(f"Returning cached roadmap for: {safe_goal} ({safe_level})", extra={"cache_hit": True})
        if user_id:
            from services.progress_manager import progress_manager
            await progress_manager.send_progress(user_id, "roadmap_generating", 100, "Loaded from cache.")
        return cached

    # Emit progress if user_id is provided
    if user_id:
        from services.progress_manager import progress_manager
        await progress_manager.send_progress(user_id, "roadmap_generating", 10, "Analyzing career goal...")

    try:
        provider = get_ai_provider(is_premium)
        result = await provider.generate_json(
            prompt=user_msg,
            system_prompt=ROADMAP_SYSTEM_PROMPT,
        )

        if user_id:
            from services.progress_manager import progress_manager
            await progress_manager.send_progress(user_id, "roadmap_generating", 90, "Processing AI response...")

        # If Ollama returned an error wrapper, fall back
        if "error" in result and "phases" not in result:
            logger.warning("Ollama returned unparseable response, using fallback")
            return _fallback_roadmap(safe_goal, safe_level)

        # Ensure schema consistency
        result.setdefault("career_tag_progress", f"0% {safe_goal}")
        for phase in result.get("phases", []):
            phase.setdefault("estimated_days", 7)
            phase.setdefault("estimated_duration", f"{phase['estimated_days']} days")
            phase.setdefault("skills", [])

        # Store in Redis cache for 24h
        await ai_cache.set(cache_key, result, ttl_seconds=86400)

        return result
    except (ConnectionError, TimeoutError) as e:
        logger.error("Ollama connection issue: %s", e)
        return _fallback_roadmap(safe_goal, safe_level)
    except Exception as e:
        logger.error("AI roadmap generation failed: %s", e)
        return _fallback_roadmap(safe_goal, safe_level)


def _fallback_roadmap(career_goal: str, level: str) -> dict:
    """Deterministic fallback when OpenAI is unavailable. EXACT same schema as AI response."""
    difficulty_map = {"Beginner": "easy", "Intermediate": "medium", "Advanced": "hard"}
    base_diff = difficulty_map.get(level, "easy")
    return {
        "career_goal": career_goal,
        "career_tag_progress": f"0% {career_goal}",
        "phases": [
            {
                "name": "Phase 1: Foundations",
                "difficulty": base_diff,
                "topics": ["Core concepts", "Environment setup", "Basic tools"],
                "skills": ["Problem solving", "Research skills"],
                "estimated_days": 14,
                "estimated_duration": "2-3 weeks",
            },
            {
                "name": "Phase 2: Core Skills",
                "difficulty": "medium",
                "topics": ["Primary frameworks", "Best practices", "Common patterns"],
                "skills": ["Implementation", "Debugging"],
                "estimated_days": 28,
                "estimated_duration": "4-6 weeks",
            },
            {
                "name": "Phase 3: Advanced Application",
                "difficulty": "hard",
                "topics": ["Real-world projects", "System design", "Optimization"],
                "skills": ["Architecture", "Performance tuning"],
                "estimated_days": 42,
                "estimated_duration": "4-8 weeks",
            },
        ],
        "career_outcome": f"Job-ready {career_goal}",
        "industry_alignment": "Aligned with current industry demand",
        "learning_path_strategy": "Progressive difficulty with practical projects",
        "prerequisites": [],
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2.  TEST GENERATION (10 MCQ + 5 Short + 2 Coding = 100 marks)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

TEST_SYSTEM_PROMPT = """You are an expert exam generator for a career learning platform.

Generate a 100-mark exam for the given topics. The exam MUST include EXACTLY:
- 10 MCQ questions (multiple choice, 4 options each) — 5 marks each = 50 marks total
- 5 Short-answer / definition questions — 5 marks each = 25 marks total
- 2 Coding / practical questions — 12.5 marks each = 25 marks total

Total = 17 questions = 100 marks

OUTPUT FORMAT (STRICT JSON):
{
  "questions": [
    {
      "index": 1,
      "type": "mcq",
      "topic": "...",
      "question": "...",
      "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
      "correct_answer": "A",
      "explanation": "This is correct because...",
      "points": 5
    },
    {
      "index": 11,
      "type": "definition",
      "topic": "...",
      "question": "Define ...",
      "correct_answer": "...",
      "explanation": "...",
      "points": 5
    },
    {
      "index": 16,
      "type": "coding",
      "topic": "...",
      "question": "Write a function that ...",
      "correct_answer": "def example(): ...",
      "explanation": "...",
      "points": 12.5
    }
  ],
  "total_marks": 100
}

RULES:
- Exactly 10 MCQs (50 marks), 5 definitions (25 marks), 2 coding (25 marks)
- Total marks MUST add up to exactly 100
- Every question MUST have an "explanation" field
- Questions must be relevant to the topics given
- Difficulty should match the provided difficulty level
- Return ONLY valid JSON, no markdown fences"""


async def generate_phase_test(
    topics: list[str],
    difficulty: str,
    career_goal: str,
    user_id: Optional[int] = None,
    is_premium: bool = False,
) -> dict:
    """Generate a 100-mark test for a phase."""
    safe_goal = sanitize_ai_input(career_goal)
    safe_topics = [sanitize_ai_input(t, max_length=100) for t in topics]

    user_msg = (
        f"Career: {safe_goal}\n"
        f"Difficulty: {difficulty}\n"
        f"Topics: {', '.join(safe_topics)}"
    )

    if user_id:
        from services.progress_manager import progress_manager
        await progress_manager.send_progress(user_id, "test_generating", 10, "Creating exam questions...")

    try:
        provider = get_ai_provider(is_premium)
        result = await provider.generate_json(
            prompt=user_msg,
            system_prompt=TEST_SYSTEM_PROMPT,
        )

        if user_id:
            from services.progress_manager import progress_manager
            await progress_manager.send_progress(user_id, "test_generating", 90, "Finalizing questions...")

        # If Ollama returned unparseable response, fall back
        if "error" in result and "questions" not in result:
            logger.warning("Ollama test response unparseable, using fallback")
            return _fallback_test(safe_topics)

        # Ensure all questions have explanation
        for q in result.get("questions", []):
            q.setdefault("explanation", "No explanation provided.")

        return result
    except (ConnectionError, TimeoutError) as e:
        logger.error("Ollama connection issue for test gen: %s", e)
        return _fallback_test(safe_topics)
    except Exception as e:
        logger.error("AI test generation failed: %s", e)
        return _fallback_test(safe_topics)


def _fallback_test(topics: list[str]) -> dict:
    """Deterministic fallback test. EXACT same schema: 10 MCQ + 5 short + 2 coding = 100 marks."""
    questions = []
    idx = 1

    # Pad topics to ensure enough for all questions
    padded_topics = topics[:]
    while len(padded_topics) < 10:
        padded_topics.append(padded_topics[len(padded_topics) % max(1, len(topics))])

    # 10 MCQs — 5 points each = 50 marks
    for i in range(10):
        t = padded_topics[i % len(padded_topics)]
        questions.append({
            "index": idx, "type": "mcq", "topic": t,
            "question": f"Which of the following best describes {t}?",
            "options": [
                f"A) Core definition of {t}",
                f"B) Unrelated concept",
                f"C) Partially correct description",
                f"D) None of the above",
            ],
            "correct_answer": "A",
            "explanation": f"Option A correctly defines {t} as a fundamental concept in this domain.",
            "points": 5,
        })
        idx += 1

    # 5 Short-answer / definition — 5 points each = 25 marks
    for i in range(5):
        t = padded_topics[i % len(padded_topics)]
        questions.append({
            "index": idx, "type": "definition", "topic": t,
            "question": f"Define {t} and explain its importance in professional practice.",
            "correct_answer": f"{t} is a fundamental concept that involves understanding core principles and applying them effectively in real-world scenarios.",
            "explanation": f"A complete answer should cover the definition, key characteristics, and practical applications of {t}.",
            "points": 5,
        })
        idx += 1

    # 2 Coding / practical — 12.5 points each = 25 marks
    for i in range(2):
        t = padded_topics[i % len(padded_topics)]
        questions.append({
            "index": idx, "type": "coding", "topic": t,
            "question": f"Write a practical code example demonstrating {t}. Include comments explaining your approach.",
            "correct_answer": f"# Example demonstrating {t}\ndef example_{t.lower().replace(' ', '_')}():\n    # Implementation here\n    pass",
            "explanation": f"The solution should demonstrate understanding of {t} with working code and clear comments.",
            "points": 12.5,
        })
        idx += 1

    return {"questions": questions, "total_marks": sum(q["points"] for q in questions)}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 3.  GRADING
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

GRADING_SYSTEM_PROMPT = """You are a strict but fair exam grader.

You will receive a list of questions with their correct answers and the student's answers.
Grade each answer and return a JSON array of results.

OUTPUT FORMAT (STRICT JSON):
{
  "results": [
    {
      "index": 1,
      "is_correct": true,
      "points_earned": 5,
      "points_possible": 5,
      "feedback": "Correct!"
    }
  ],
  "total_score": 85,
  "total_possible": 100,
  "weak_topics": ["topic1", "topic2"],
  "strong_topics": ["topic3"],
  "overall_feedback": "..."
}

RULES:
- For MCQ: exact match only
- For definitions: partial credit allowed (0, 50%, 100%)
- For coding: evaluate correctness of logic, partial credit allowed
- Return ONLY valid JSON"""


async def grade_test(
    questions: list[dict],
    answers: list[dict],
    user_id: Optional[int] = None,
    is_premium: bool = False,
) -> dict:
    """Grade submitted answers using AI or simple matching."""
    if user_id:
        from services.progress_manager import progress_manager
        await progress_manager.send_progress(user_id, "test_grading", 10, "Evaluating answers...")

    grading_input = json.dumps({"questions": questions, "student_answers": answers})
    try:
        provider = get_ai_provider(is_premium)
        result = await provider.generate_json(
            prompt=grading_input,
            system_prompt=GRADING_SYSTEM_PROMPT,
        )

        if user_id:
            from services.progress_manager import progress_manager
            await progress_manager.send_progress(user_id, "test_grading", 90, "Finalizing results...")

        # If Ollama returned unparseable response, fall back
        if "error" in result and "results" not in result:
            logger.warning("Ollama grading response unparseable, using fallback")
            return _fallback_grade(questions, answers)

        return result
    except (ConnectionError, TimeoutError) as e:
        logger.error("Ollama connection issue for grading: %s", e)
        return _fallback_grade(questions, answers)
    except Exception as e:
        logger.error("AI grading failed: %s", e)
        return _fallback_grade(questions, answers)


def _fallback_grade(questions: list[dict], answers: list[dict]) -> dict:
    """Simple grading without AI — exact match for MCQs, partial for others."""
    answer_map = {a["index"]: a.get("answer", "") for a in answers}
    results = []
    total_score = 0
    total_possible = 0
    topic_scores: dict[str, list[bool]] = {}

    for q in questions:
        idx = q["index"]
        pts = q.get("points", 10)
        total_possible += pts
        user_ans = answer_map.get(idx, "").strip().upper()
        correct = q.get("correct_answer", "").strip().upper()
        topic = q.get("topic", "unknown")

        if q["type"] == "mcq":
            is_correct = user_ans == correct
        else:
            # Simple substring match for fallback
            is_correct = correct[:20].lower() in user_ans.lower() if user_ans else False

        earned = pts if is_correct else 0
        total_score += earned
        results.append({
            "index": idx, "is_correct": is_correct,
            "points_earned": earned, "points_possible": pts,
            "feedback": "Correct!" if is_correct else "Incorrect",
        })
        topic_scores.setdefault(topic, []).append(is_correct)

    weak = [t for t, scores in topic_scores.items() if sum(scores) / len(scores) < 0.5]
    strong = [t for t, scores in topic_scores.items() if sum(scores) / len(scores) >= 0.8]

    return {
        "results": results,
        "total_score": total_score,
        "total_possible": total_possible,
        "weak_topics": weak,
        "strong_topics": strong,
        "overall_feedback": f"Score: {total_score}/{total_possible}",
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 4.  CAREER TAG COMPUTATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def compute_career_tag(
    career_goal: str,
    total_phases: int,
    completed_phases: int,
    average_score: float,
) -> dict:
    """Calculate dynamic career progress tag."""
    if total_phases == 0:
        return {"tag": f"0% {career_goal}", "percentage": 0.0}

    # 60% weight on phase completion, 40% on score quality
    phase_pct = (completed_phases / total_phases) * 100
    score_factor = min(average_score / 100, 1.0)
    overall = (phase_pct * 0.6) + (score_factor * 100 * 0.4)
    overall = round(min(overall, 100), 1)

    return {"tag": f"{overall}% {career_goal}", "percentage": overall}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 5.  ADAPTIVE DIFFICULTY ADJUSTMENT (ENHANCED)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def get_adaptation_adjustments(
    average_score: float,
    total_tests: int,
    weak_topics: list[str],
    wrong_answer_patterns: dict | None = None,
    failure_count: int = 0,
    success_rate: float = 0.0,
) -> dict:
    """
    Decide pace and difficulty adjustments based on performance.

    Enhanced with:
    - failure_count: consecutive failures on a phase
    - success_rate: overall pass rate across all tests
    - wrong_answer_patterns: {"topic": error_count} for topic weighting
    """
    if total_tests == 0:
        return {
            "pace": "normal",
            "difficulty": "easy",
            "recommendations": ["Complete your first phase to start adaptive learning"],
        }

    patterns = wrong_answer_patterns or {}
    recommendations = []

    # Priority 1: Failure count overrides (struggling user)
    if failure_count > 3:
        pace = "slow"
        difficulty = "easy"
        recommendations.append("Multiple failures detected — simplifying content")
        recommendations.append("Mandatory review of weak topics before next attempt")
        recommendations.append("Extra practice questions will be provided")
        if weak_topics:
            recommendations.append(f"Critical weak areas: {', '.join(weak_topics[:5])}")

    # Priority 2: High success rate → accelerate
    elif success_rate > 80:
        pace = "fast"
        difficulty = "hard"
        recommendations.append("Excellent performance — increasing difficulty")
        recommendations.append("Skipping basic repetition for mastered skills")
        recommendations.append("Unlocking advanced topics earlier")

    # Priority 3: Score-based adjustment
    elif average_score < 60:
        pace = "slow"
        difficulty = "easy"
        recommendations.append("Simplify explanations and reduce complexity")
        recommendations.append("Add revision phases for weak topics")
        recommendations.append("Increase practice questions before advancing")
        if weak_topics:
            recommendations.append(f"Focus on weak areas: {', '.join(weak_topics[:5])}")

    elif average_score < 80:
        pace = "normal"
        difficulty = "medium"
        if weak_topics:
            recommendations.append(f"Review weak topics: {', '.join(weak_topics[:3])}")
        recommendations.append("Maintain current pace with targeted practice")

    else:
        pace = "fast"
        difficulty = "hard"
        recommendations.append("Increase difficulty and accelerate roadmap")
        recommendations.append("Unlock advanced topics earlier")
        recommendations.append("Skip basic repetition for mastered skills")

    # Topic weighting from wrong answer patterns
    if patterns:
        # Find topics with most errors
        sorted_topics = sorted(patterns.items(), key=lambda x: -x[1])
        top_struggling = [t for t, count in sorted_topics[:3] if count >= 2]
        if top_struggling:
            recommendations.append(
                f"High error rate in: {', '.join(top_struggling)} — prioritize review"
            )

    return {
        "pace": pace,
        "difficulty": difficulty,
        "recommendations": recommendations,
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 6.  EXTRA PRACTICE & TOPIC REVISION (NEW)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PRACTICE_SYSTEM_PROMPT = """You are a patient tutor. The student is struggling with certain topics.
Generate simplified explanations and 5 practice questions to help them improve.

OUTPUT FORMAT (STRICT JSON):
{
  "simplified_explanations": [
    {"topic": "...", "explanation": "...", "key_points": ["...", "..."], "real_world_example": "..."}
  ],
  "practice_questions": [
    {"index": 1, "topic": "...", "question": "...", "correct_answer": "...", "hint": "...", "points": 5}
  ]
}

RULES:
- Use simple language
- Include real-world examples
- Each question should have a hint
- Return ONLY valid JSON"""


async def generate_extra_practice(
    weak_topics: list[str],
    difficulty: str = "easy",
    career_goal: str = "",
    is_premium: bool = False,
) -> dict:
    """Generate extra practice material for struggling users."""
    safe_topics = [sanitize_ai_input(t, max_length=100) for t in weak_topics]

    user_msg = (
        f"Career: {sanitize_ai_input(career_goal)}\n"
        f"Difficulty: {difficulty}\n"
        f"Weak topics needing practice: {', '.join(safe_topics)}"
    )

    try:
        provider = get_ai_provider(is_premium)
        result = await provider.generate_json(
            prompt=user_msg,
            system_prompt=PRACTICE_SYSTEM_PROMPT,
        )

        if "error" in result and "practice_questions" not in result:
            logger.warning("Ollama practice response unparseable, using fallback")
            return _fallback_practice(safe_topics)

        return result
    except (ConnectionError, TimeoutError) as e:
        logger.error("Ollama connection issue for practice gen: %s", e)
        return _fallback_practice(safe_topics)
    except Exception as e:
        logger.error("AI extra practice generation failed: %s", e)
        return _fallback_practice(safe_topics)


def _fallback_practice(weak_topics: list[str]) -> dict:
    """Fallback practice material."""
    explanations = []
    questions = []
    idx = 1

    for t in weak_topics[:5]:
        explanations.append({
            "topic": t,
            "explanation": f"{t} is a fundamental concept. Start by understanding the basics and building from there.",
            "key_points": [
                f"Understand what {t} means",
                f"Practice with simple examples",
                f"Apply {t} in small projects",
            ],
            "real_world_example": f"In professional settings, {t} is used to solve practical problems efficiently.",
        })
        questions.append({
            "index": idx, "topic": t,
            "question": f"In your own words, explain the concept of {t} and give one example.",
            "correct_answer": f"{t} involves understanding and applying core principles...",
            "hint": f"Think about why {t} matters in this field.",
            "points": 5,
        })
        idx += 1

    return {
        "simplified_explanations": explanations,
        "practice_questions": questions,
    }


REVISION_SYSTEM_PROMPT = """You are a learning coach helping a student review topics before a test.
Generate concise revision notes with key concepts, mnemonics, and quick-check questions.

OUTPUT FORMAT (STRICT JSON):
{
  "revision_notes": [
    {
      "topic": "...",
      "summary": "...",
      "key_concepts": ["..."],
      "common_mistakes": ["..."],
      "mnemonic": "...",
      "quick_check": {"question": "...", "answer": "..."}
    }
  ]
}

RULES:
- Keep summaries concise (2-3 sentences)
- Focus on exam-relevant content
- Include common mistakes to avoid
- Return ONLY valid JSON"""


async def generate_topic_revision(
    topics: list[str],
    difficulty: str = "medium",
    career_goal: str = "",
    is_premium: bool = False,
) -> dict:
    """Generate revision material for a set of topics."""
    safe_topics = [sanitize_ai_input(t, max_length=100) for t in topics]

    user_msg = (
        f"Career: {sanitize_ai_input(career_goal)}\n"
        f"Difficulty: {difficulty}\n"
        f"Topics to review: {', '.join(safe_topics)}"
    )

    try:
        provider = get_ai_provider(is_premium)
        result = await provider.generate_json(
            prompt=user_msg,
            system_prompt=REVISION_SYSTEM_PROMPT,
        )

        if "error" in result and "revision_notes" not in result:
            logger.warning("Ollama revision response unparseable, using fallback")
            return _fallback_revision(safe_topics)

        return result
    except (ConnectionError, TimeoutError) as e:
        logger.error("Ollama connection issue for revision gen: %s", e)
        return _fallback_revision(safe_topics)
    except Exception as e:
        logger.error("AI revision generation failed: %s", e)
        return _fallback_revision(safe_topics)


def _fallback_revision(topics: list[str]) -> dict:
    """Fallback revision material."""
    notes = []
    for t in topics:
        notes.append({
            "topic": t,
            "summary": f"{t} is a key concept you need to master. Focus on understanding the fundamentals and practice applying them.",
            "key_concepts": [
                f"Definition of {t}",
                f"How {t} is applied in practice",
                f"Common use cases for {t}",
            ],
            "common_mistakes": [
                f"Confusing {t} with related concepts",
                f"Skipping foundational aspects of {t}",
            ],
            "mnemonic": f"Remember: {t[0].upper()} = key to success",
            "quick_check": {
                "question": f"What is the primary purpose of {t}?",
                "answer": f"{t} serves to provide foundational knowledge and practical skills in this domain.",
            },
        })
    return {"revision_notes": notes}
