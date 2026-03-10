# Skylark BI Agent (Monday.com Integration)

An intelligent Business Intelligence prototype that automatically reads Monday.com Deals and Work Orders boards (or CSV fallbacks) and provides executive summaries via a beautiful conversational UI.

## Features
1. **Dynamic Integrations**: Polls Monday.com via GraphQL. Falls back to local CSVs gracefully.
2. **Data Resiliency**: Built-in Pandas cleaning logic to handle missing dates, missing values, and messy text.
3. **Conversational Insights**: Users can ask natural language questions (e.g. "What's our pipeline looking like?"). The agent extracts the intent, calculates metrics using Pandas, and uses the Groq LLM (llama3-70b-8192) to generate an executive-friendly response.
4. **Leadership Update**: A one-click button to compile the week's performance across pipeline value, work execution, and data risk/warnings.
5. **Beautiful UI**: Modern, dark-mode CSS inspired by premium SaaS apps.

## Prerequisites
- Python 3.9+
- A valid Groq API Key and Monday.com API Key (provided via `.env`).

## Setup Instructions

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Configure Environment Variables**
Ensure you have a `.env` file at the root of the project with:
```
GROQ_API_KEY=gsk_your_key_here
MONDAY_API_KEY=your_monday_token_here
```

3. **Run the Application**
```bash
python main.py
```
*(This will automatically launch Streamlit)*

## Project Structure
- `/agent`: LLM integration (Groq orchestrator)
- `/config`: Environment settings
- `/data`: CSV fallback data
- `/decision_log`: Architectural reasoning
- `/integrations`: External API logic (Monday.com)
- `/processing`: Data cleaning and Pandas analytics
- `/ui`: Streamlit frontend and CSS
