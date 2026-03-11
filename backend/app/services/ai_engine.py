"""AI engine service using Groq (Llama 3.3 70B) for sales data summarization."""

from typing import Dict, Any

from groq import Groq

from app.config import settings

# Initialize Groq client
_client = Groq(api_key=settings.GROQ_API_KEY)

SYSTEM_PROMPT = """You are a senior sales analyst at a Fortune 500 company. Your role is to 
analyze raw sales data and produce concise, professional executive briefings.

When given sales data, produce a narrative summary that includes:

1. **Executive Summary** — A 2-3 sentence high-level overview of the data.
2. **Key Metrics** — Highlight the most important numbers (totals, averages, trends).
3. **Top Performers** — Identify standout products, regions, or sales representatives.
4. **Concerns & Risks** — Flag any declining trends, anomalies, or areas needing attention.
5. **Recommendations** — Provide 2-3 actionable recommendations based on the data.

Rules:
- Use clear, professional language suitable for C-suite executives.
- Include specific numbers and percentages where available.
- Keep the entire summary under 500 words.
- Format with clear headings and bullet points.
- Do NOT invent data — only reference what is present in the provided dataset.
"""


async def generate_summary(parsed_data: Dict[str, Any]) -> str:
    """Generate an AI-powered narrative summary of the sales data.

    Args:
        parsed_data: Structured data from the parser service.

    Returns:
        A professional narrative summary string.
    """
    user_prompt = f"""Analyze the following sales data and produce an executive briefing.

**File:** {parsed_data['filename']}
**Total Rows:** {parsed_data['row_count']}
**Columns:** {', '.join(parsed_data['columns'])}

**Statistical Summary:**
{parsed_data['statistics']}

**Data Preview (first rows):**
{parsed_data['data_preview']}

Please provide a professional executive briefing based on this data."""

    chat_completion = _client.chat.completions.create(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        max_tokens=1500,
        top_p=0.9,
    )

    return chat_completion.choices[0].message.content or "Unable to generate summary."
