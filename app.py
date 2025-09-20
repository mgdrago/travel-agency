import io
import os
from datetime import datetime

from bs4 import BeautifulSoup, Tag
from docx import Document
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash, send_file

from agent.db import init_db, save_plan, list_plans, get_plan, clear_plans
from agent.search import tavily_search
from agent.extract import fetch_and_extract
from agent.summarize import summarize_with_llm
from agent.weather import get_simple_weather

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "dev-secret-change-me")
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"

init_db()


def _prepare_fallback_chunks(sources):
    chunks = []
    for src in sources:
        title = src.get("title") or src.get("url")
        url = src.get("url") or ""
        if title:
            snippet = f"Summary hint: {title}"
            if url:
                snippet += f" ({url})"
            chunks.append(snippet)
    return chunks or ["Plan overview placeholder"]


def _plan_to_docx(plan: dict) -> io.BytesIO:
    doc = Document()
    doc.add_heading(plan.get("goal") or "Task Plan", level=1)

    weather = plan.get("weather") or {}
    if weather.get("city"):
        doc.add_paragraph(
            "Weather for {city}: {temp} deg C, {desc}".format(
                city=weather.get("city"),
                temp=weather.get("temp_c", "?"),
                desc=weather.get("desc", "Details unavailable"),
            )
        )

    html = plan.get("report", "")
    soup = BeautifulSoup(html, "html.parser")

    def walk(node):
        for child in node.children:
            if not isinstance(child, Tag):
                continue
            name = (child.name or "").lower()
            if name == "h1":
                doc.add_heading(child.get_text(strip=True), level=1)
            elif name == "h2":
                doc.add_heading(child.get_text(strip=True), level=1)
            elif name == "h3":
                doc.add_heading(child.get_text(strip=True), level=2)
            elif name == "p":
                text = child.get_text(" ", strip=True)
                if text:
                    doc.add_paragraph(text)
            elif name == "li":
                text = child.get_text(" ", strip=True)
                if text:
                    doc.add_paragraph(text, style="List Bullet")
            else:
                walk(child)

    walk(soup)

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


def _safe_filename(goal: str) -> str:
    base = goal or "plan"
    cleaned = "".join(ch if ch.isalnum() or ch in "-_. " else "_" for ch in base)
    cleaned = " ".join(cleaned.split())
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    return f"{cleaned[:40] or 'plan'}-{timestamp}.docx"


@app.get("/")
def index():
    plans = list_plans(limit=100)
    return render_template("index.html", plans=plans, demo=DEMO_MODE)


@app.post("/plan")
def create_plan():
    goal = request.form.get("goal", "").strip()
    location = request.form.get("location", "").strip()
    if not goal:
        flash("Please describe the goal you want to plan for.", "error")
        return redirect(url_for("index"))

    sources = tavily_search(goal, max_results=3)
    if not sources:
        flash("Could not gather supporting sources. Please try again.", "error")
        return redirect(url_for("index"))

    extracted, kept = [], []
    for src in sources:
        text, err = fetch_and_extract(src["url"])
        kept.append(src)
        if text:
            extracted.append(text)

    if not extracted:
        extracted = _prepare_fallback_chunks(kept)
        flash(
            "Sources were found but detailed content could not be extracted. Generated plan from high-level context instead.",
            "warning",
        )

    weather = get_simple_weather(location) if location else {}

    plan_html = summarize_with_llm(goal, kept, extracted, weather or None)
    clear_plans()
    plan_id = save_plan(goal=goal, links=kept, report=plan_html, weather=weather)
    flash("Plan generated and saved!", "success")
    return redirect(url_for("view_plan", plan_id=plan_id))


@app.post("/history/clear")
def clear_history():
    clear_plans()
    flash("Plan history cleared.", "success")
    return redirect(url_for("index"))


@app.get("/plan/<int:plan_id>")
def view_plan(plan_id: int):
    data = get_plan(plan_id)
    if not data:
        flash("Plan not found.", "error")
        return redirect(url_for("index"))
    return render_template("report.html", report=data)


@app.get("/plan/<int:plan_id>/download")
def download_plan(plan_id: int):
    data = get_plan(plan_id)
    if not data:
        flash("Plan not found.", "error")
        return redirect(url_for("index"))
    buffer = _plan_to_docx(data)
    filename = _safe_filename(data.get("goal", "plan"))
    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)