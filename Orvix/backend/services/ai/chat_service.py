import logging
from typing import Optional
from services.ai import get_ai_provider

logger = logging.getLogger(__name__)

# Basic in-memory context store (User ID -> List of messages)
_chat_history: dict[int, list[dict[str, str]]] = {}
MAX_HISTORY_PAIRS = 5  # Keeps 5 interactions

async def process_chat_message(
    user_id: int,
    message: str,
    is_premium: bool = False,
    roadmap_context: Optional[str] = None
) -> str:
    """Process an AI mentor chat message with history context."""
    if user_id not in _chat_history:
        _chat_history[user_id] = []
        
    history = _chat_history[user_id]
    history.append({"role": "user", "content": message})
    
    # Prune history to MAX_HISTORY_PAIRS * 2
    if len(history) > MAX_HISTORY_PAIRS * 2:
        _chat_history[user_id] = history[-(MAX_HISTORY_PAIRS * 2):]
        history = _chat_history[user_id]
        
    # Build prompt with history
    context_str = ""
    if len(history) > 1:
        context_str = "Conversation Context:\n"
        for msg in history[:-1]:
            role = "User" if msg["role"] == "user" else "AI Mentor"
            context_str += f"{role}: {msg['content']}\n"
    
    full_prompt = f"{context_str}\nUser: {message}" if context_str else message
    
    # Build system prompt — inject roadmap context if available
    base_system = "You are an expert AI Career Mentor. Provide highly actionable, concise, and professional answers."
    if roadmap_context:
        system_prompt = (
            f"{base_system}\n\n"
            f"The user is currently following this learning roadmap:\n{roadmap_context}\n\n"
            "Use this roadmap as context when answering questions. You can reference specific phases "
            "and topics from it to give tailored, relevant advice."
        )
    else:
        system_prompt = base_system
    
    try:
        provider = get_ai_provider(is_premium)
        reply = await provider.generate_text(
            prompt=full_prompt,
            system_prompt=system_prompt
        )
        if isinstance(reply, dict) and "error" in reply:
            raise RuntimeError(reply["error"])
            
        history.append({"role": "ai", "content": reply})
        return reply
    except Exception as e:
        logger.error(f"Failed to generate chat response for user {user_id}: {e}")
        # Don't keep the user message if it failed, so they can retry
        history.pop()  
        raise
