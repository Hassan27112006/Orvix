"""
Tests for adaptive learning components.
Tests cover fallback schemas, cache behavior, and rate limiter logic.
"""
import pytest
from datetime import datetime, timezone, timedelta
import asyncio

from services.cache import AICache
from services.rate_limit import AIRateLimiter
from services.ai_engine import _fallback_roadmap, _fallback_test

def test_cache_set_and_get():
    cache = AICache()
    cache.set("key1", {"data": "value"}, ttl_seconds=1)
    
    # Should be present immediately
    assert cache.get("key1") == {"data": "value"}
    
    # Invalidate should remove it
    cache.invalidate("key1")
    assert cache.get("key1") is None

def test_fallback_roadmap_schema():
    """Verify fallback roadmap schema EXACTLY matches the structured JSON requirement (10+5+2 split not relevant here, but schema structure is)."""
    roadmap = _fallback_roadmap("Python Backend Developer", "Beginner")
    
    assert "phases" in roadmap
    assert "career_outcome" in roadmap
    assert "industry_alignment" in roadmap
    assert "career_tag_progress" in roadmap
    
    assert len(roadmap["phases"]) == 3
    for p in roadmap["phases"]:
        assert "name" in p
        assert "difficulty" in p
        assert "topics" in p
        assert "estimated_days" in p
        assert p["estimated_days"] > 0

def test_fallback_test_schema():
    """Verify fallback test schema exactly matches the 10 MCQ + 5 Short + 2 Coding = 100 marks requirement."""
    test = _fallback_test("Backend basics", "easy")
    
    assert "questions" in test
    assert "total_marks" in test
    assert test["total_marks"] == 100
    
    questions = test["questions"]
    assert len(questions) == 17
    
    mcq_count = 0
    short_count = 0
    coding_count = 0
    
    for q in questions:
        assert "index" in q
        assert "type" in q
        assert "question" in q
        assert "topic" in q
        assert "correct_answer" in q
        assert "explanation" in q
        
        if q["type"] == "mcq":
            mcq_count += 1
            assert "options" in q
            assert len(q["options"]) == 4
        elif q["type"] == "short-answer":
            short_count += 1
        elif q["type"] == "coding":
            coding_count += 1
            
    assert mcq_count == 10
    assert short_count == 5
    assert coding_count == 2

def test_rate_limiter():
    """Rate limiter should block after exceeding per-user limit."""
    limiter = AIRateLimiter(max_user_per_hour=2, max_ip_per_hour=5)
    
    user_id = 999
    ip = "127.0.0.1"
    
    # Request 1 - should pass
    asyncio.run(limiter.check_limit(user_id, ip))
    
    # Request 2 - should pass
    asyncio.run(limiter.check_limit(user_id, ip))
    
    # Request 3 - should fail (user limit hit)
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as exc:
        asyncio.run(limiter.check_limit(user_id, ip))
    
    assert exc.value.status_code == 429
    assert "AI rate limit exceeded" in str(exc.value.detail)
