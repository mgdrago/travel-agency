# Calm Planning Agent

An AI assistant that turns a natural-language goal into an organised day-by-day or step-by-step plan. It combines a web search API, structured content extraction, an optional LLM, and a free weather feed (Open-Meteo) to ground plans in real-world context. Every plan is saved to SQLite and can be downloaded as a Word document for sharing.

## How it works
`
Goal form (Flask)
      |
      v
Tavily search API --> Fetch & extract content (Trafilatura / pypdf)
      |
      v
LLM planner (OpenAI or Gemini) + Weather hint (Open-Meteo)
      |
      v
Save HTML plan in SQLite --> Render in calming UI --> Optional .docx export
`

## Setup
1. Python 3.10+
2. Create a virtual environment and install dependencies:
   `bash
   python -m venv .venv
   .venv\\Scripts\\activate  # on Windows
   # source .venv/bin/activate   # on macOS/Linux
   pip install --upgrade pip
   pip install -r requirements.txt
   `
3. Configure environment variables in .env:
   `ini
   FLASK_SECRET=change-me
   DEMO_MODE=false          # set true to skip external calls
   TAVILY_API_KEY=your-key  # required for live search
   OPENAI_API_KEY=...       # optional (or use GEMINI_API_KEY)
   GEMINI_API_KEY=...       # optional alternative
   `
   Weather data comes from Open-Meteo and needs no key. When DEMO_MODE=true, the app uses mocked search, weather, and plan data so you can record the demo without credentials.
4. Run the development server:
   `ash
   python app.py
   # open http://localhost:5000
   `

## Example goals
1. **"Plan a 2-day vegetarian food tour in Hyderabad."**
   - Day 1 suggests exploring Sindhi Colony breakfast stalls, lunch at Chutneys, heritage walk around Charminar, and Hussain Sagar sunset snacks, referencing local food blogs.
   - Day 2 highlights Bawarchi biryani alternatives, guided cooking class ideas, and light evening chai crawls, with weather tips if Hyderabad showers are expected.
2. **"Organise a 5-step daily study routine for learning Python."**
   - Plan splits mornings for theory review, midday coding drills, afternoon project work, evening reflection, and weekly recap, linking to recommended free resources.

Use the web UI to enter new goals, preview the generated plan, download a Word copy, and revisit it via the Plan History list (only the latest plan is kept to stay focused).

## Demo recording checklist
Record (<= 3 min) covering: enter a goal -> show the generated plan (mention weather/context) -> download the Word file -> navigate back later via Plan History.

## AI assistance disclosure
This project was built with iterative help from an AI coding assistant for planning the implementation, editing the Flask views, styling the front end, and writing this README.