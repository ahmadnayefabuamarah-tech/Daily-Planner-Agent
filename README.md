# 🤖 Daily Planner AI Agent

An intelligent daily task management and scheduling assistant built with **FastAPI**, **LangGraph**, **SQLAlchemy (SQLite)**, **Google Gemini**, and **Streamlit**.

## ✨ Key Features
- **Natural Language Task Management:** Add, list, complete, and delete tasks in Arabic or English.
- **Smart Daily Scheduling:** Automatically prioritizes pending tasks (`high`, `medium`, `low`) and suggests a realistic daily timeline.
- **Stateful Agent Architecture:** Built with **LangGraph** (`StateGraph`, `ToolNode`, and `MemorySaver` for multi-turn conversation context).
- **Full-Stack Interface:** Interactive **Streamlit** chat UI with live task synchronization + **FastAPI** REST backend.
- **Production Ready:** Includes `pytest` test suite and multi-container **Docker Compose** setup.

## 🛠️ Tech Stack
- **Backend:** FastAPI, SQLAlchemy, SQLite, Pydantic
- **AI & Orchestration:** LangGraph, LangChain, Google Gemini (`gemini-3.5-flash-lite`)
- **Frontend:** Streamlit
- **Testing & DevOps:** Pytest, Docker, Docker Compose

## 🚀 Quick Start (Local)
1. Clone the repository and create a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt


Create a .env file in the root directory:

Code snippet
GEMINI_API_KEY=your_api_key_here
Run the FastAPI backend:

Bash
uvicorn app.main:app --reload
Run the Streamlit frontend (in a second terminal):

Bash
streamlit run frontend.py
🐳 Run with Docker
Bash
docker compose up --build