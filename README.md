# Business Plan Generator AI 🚀

A production-ready, modular multi-agent system powered by **CrewAI** and **Streamlit**. This application orchestrates three specialized AI agents to collaborate and build comprehensive startup business plans.

---

## Project Structure

```text
business-plan-ai/
│
├── agents.py          # CrewAI agents (Business Analyst, Market Researcher, Writer)
├── tasks.py           # CrewAI tasks definitions (sequential execution)
├── crew.py            # Crew assembly and kickoff execution
├── app.py             # Streamlit visual frontend with real-time logs console
├── config.py          # API key checks, LLM configurations, and logging setup
├── requirements.txt   # Project dependencies
├── .env.example       # Template for API keys configuration
└── README.md          # Project documentation
```

---

## Multi-Agent Design

The application uses **exactly 3 agents** collaborating sequentially:

1. **Senior Business Analyst**: Analyzes the startup idea to define the Target Audience, Problem Statement, Solution, and Unique Value Proposition (UVP).
2. **Market Research Specialist**: Explores the competitive landscape, opportunities, and risks from pre-existing model knowledge.
3. **Professional Business Plan Writer**: Synthesizes the outputs into a polished executive-ready business plan including a Revenue Model and Conclusion.

---

## Getting Started

### Prerequisites

- Python 3.10+ (tested on Python 3.13)
- `uv` package installer (highly recommended for performance) or `pip`

### Setup Instructions

1. **Create and Activate a Virtual Environment:**
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *Note: If using `uv`, you can run `uv pip install -r requirements.txt`.*

3. **Configure Environment Variables:**
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Open `.env` and fill in your Gemini or OpenAI API Key:
     ```env
     GEMINI_API_KEY=your_actual_gemini_api_key
     ```
     *(Or set `OPENAI_API_KEY` to use OpenAI models).*

### Running the App

Start the Streamlit interface:
```bash
streamlit run app.py
```

Open the local URL displayed in your terminal (usually `http://localhost:8501`) to start generating business plans!
