import os
import json
import re
from typing import Optional
import httpx

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"


async def analyze_word_batch(words: list[str]) -> dict[str, dict]:
    if not DEEPSEEK_API_KEY:
        return {}

    prompt = f"""You are an English etymology expert. Analyze each word's root/affix structure.

For each word provide:
- chinese_meaning: Chinese translation
- can_breakdown: 1 if has recognizable root/affix, else 0
- root_breakdown: e.g. "re- + pert + -oire" (leave empty if not breakdownable)
- etymology: Short Chinese paragraph explaining origin and logic (3-4 sentences)
- related_words: JSON array string, e.g. ["repertory", "repertory company"]

Words: {json.dumps(words, ensure_ascii=False)}

Output JSON only, no extra text:
{{
  "word1": {{
    "chinese_meaning": "...",
    "can_breakdown": 1,
    "root_breakdown": "...",
    "etymology": "...",
    "related_words": "['...']"
  }}
}}"""

    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(
            f"{DEEPSEEK_BASE_URL}/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek-v4-flash",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1,
            },
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]

        # clean markdown code blocks
        content = content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[-1]
            content = content.rsplit("```", 1)[0].strip()

        # attempt to fix common JSON issues
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # Try to extract JSON object from content
            match = re.search(r'\{.*\}', content, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group())
                except json.JSONDecodeError:
                    pass
            print(f"  [WARN] Failed to parse DeepSeek response, returning empty")
            return {}


async def analyze_single_word(word: str) -> Optional[dict]:
    result = await analyze_word_batch([word])
    return result.get(word)