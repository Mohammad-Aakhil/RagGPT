import requests
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    OPENROUTER_API_KEY,
    OPENROUTER_CHAT_MODELS,
    OPENROUTER_TIMEOUT_SECONDS,
    OPENROUTER_SITE_URL,
    OPENROUTER_APP_NAME,
)


async def generate_answer(question: str, context_chunks: list[str]) -> str:
    """
    Generates an answer using OpenRouter chat completion based on provided context.
    Tries a list of free/fallback models from config.
    """
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": OPENROUTER_SITE_URL,
        "X-Title": OPENROUTER_APP_NAME,
    }

    context_text = "\n\n".join(context_chunks)
    system_prompt = (
        "You are a document assistant. Answer ONLY using provided context. "
        "If the answer is not in the context, say you don't know."
    )
    user_prompt = f"""Context:
\"\"\"
{context_text}
\"\"\"

Question:
{question}
"""

    last_error = None
    for model in OPENROUTER_CHAT_MODELS:
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.2,
        }

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=OPENROUTER_TIMEOUT_SECONDS)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as error:
            last_error = error
            continue

    raise RuntimeError(f"All configured chat models failed: {last_error}")
