import os
from typing import List, Dict

from dotenv import load_dotenv

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"


def _sources_to_prompt(sources: List[Dict]) -> str:
    if not sources:
        return "No structured sources available."
    lines = []
    for idx, src in enumerate(sources, start=1):
        title = src.get("title") or src.get("url") or f"Source {idx}"
        url = src.get("url") or ""
        lines.append(f"{idx}. {title} - {url}")
    return "\n".join(lines)


def _render_sources_html(sources: List[Dict]) -> str:
    if not sources:
        return ""
    items = []
    for src in sources:
        title = src.get("title") or src.get("url") or "External reference"
        url = src.get("url") or "#"
        items.append(f"<li><a href='{url}' target='_blank' rel='noopener'>{title}</a></li>")
    return f"<h3>References</h3><ul>{''.join(items)}</ul>"


def _demo_plan(goal: str, extracted_chunks: List[str], sources: List[Dict], weather_html: str) -> str:
    steps = []
    base_chunks = [chunk.strip().replace('\n', ' ') for chunk in extracted_chunks if chunk.strip()]
    if not base_chunks:
        base_chunks = [
            "Collect background information relevant to the goal.",
            "Organise findings into actionable tasks with timings.",
            "Follow up on open questions and confirm logistics.",
        ]
    for idx, chunk in enumerate(base_chunks[:3], start=1):
        snippet = chunk[:180].rstrip('. ')
        steps.append(
            f"<section class='plan-block'><h3>Day {idx}</h3><ul><li>{snippet}.</li><li>Capture decisions and next actions in a shared doc.</li><li>Check dependencies or bookings early.</li></ul></section>"
        )
    references_html = _render_sources_html(sources)
    return (
        f"<h2>Task Plan: {goal}</h2>"
        f"{weather_html}"
        "<p>This is a sample plan generated in demo mode. Adapt timings and details once real data is available.</p>"
        "<div class='plan-grid'>" + "".join(steps) + "</div>"
        "<h3>Quick Tips</h3><ul>"
        "<li>Allocate clear owners for each action.</li>"
        "<li>Track progress in a shared workspace.</li>"
        "<li>Revisit the plan when new information arrives.</li>"
        "</ul>"
        + references_html
    )


def summarize_with_llm(goal: str, sources: List[Dict], extracted_chunks: List[str], weather_hint: dict | None) -> str:
    """Return HTML plan generated via an LLM (or a deterministic fallback)."""
    weather_html = ""
    if weather_hint and weather_hint.get("city"):
        temp = weather_hint.get("temp_c", "?")
        desc = weather_hint.get("desc", "Weather unavailable")
        weather_html = (
            f"<p class='weather-note'><strong>Weather for {weather_hint['city']}:</strong> "
            f"{temp}&deg;C, {desc}</p>"
        )

    if DEMO_MODE or (not OPENAI_API_KEY and not GEMINI_API_KEY):
        return _demo_plan(goal, extracted_chunks, sources, weather_html)

    sources_prompt = _sources_to_prompt(sources)
    extracted_text = "\n\n---\n\n".join(t[:2500] for t in extracted_chunks if t)
    prompt = f"""
You are a meticulous planning assistant. Design a clear, day-by-day (or step-by-step) action plan for the goal below.
Always return valid HTML. Match this structure:
1. <h2>Task Plan: ...</h2>
2. Intro paragraph summarising intent and referencing weather if provided.
3. <div class="plan-grid"> with three or more <section class="plan-block"> elements.
   Each section needs a heading like "Day 1"/"Phase 1" and a <ul> of 3 concise actionable tasks.
   Mention supporting insights from the sources when relevant.
4. Add a <h3>Logistics & Notes</h3> block with bullet list for dependencies, tools, or follow-ups.
5. Finish with a <h3>References</h3> list using the titles/urls provided (no duplicates).

Goal: {goal}
Weather (optional): {weather_hint or {}}
Sources overview:
{sources_prompt}

Extracted source snippets:
{extracted_text or 'No extracted snippets were available.'}
"""

    messages = [
        {"role": "system", "content": "You output clean, semantic HTML only. Do not include markdown or explanations."},
        {"role": "user", "content": prompt},
    ]

    # Attempt OpenAI first, then fall back to Gemini.
    if OPENAI_API_KEY:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=OPENAI_API_KEY)
            completion = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.35,
            )
            html = completion.choices[0].message.content
            return html + _render_sources_html(sources)
        except Exception:
            pass

    if GEMINI_API_KEY:
        try:
            import google.generativeai as genai

            genai.configure(api_key=GEMINI_API_KEY)
            model = genai.GenerativeModel("gemini-1.5-flash")
            resp = model.generate_content(messages[-1]["content"])
            html = resp.text
            return html + _render_sources_html(sources)
        except Exception:
            pass

    return _demo_plan(goal, extracted_chunks, sources, weather_html)