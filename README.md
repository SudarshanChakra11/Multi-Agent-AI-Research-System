ThesisMind · Multi-Agent AI Research System

Built a full-stack Multi-Agent AI Research System (ThesisMind) using LangChain, FastAPI, Python, and React + Vite with autonomous web search, concurrent webpage scraping, structured report generation, AI-based quality evaluation, real-time Server-Sent Events (SSE) progress streaming, and editorial PDF export.

Overview

ThesisMind is an autonomous AI-powered research platform that splits complex research into specialized stages instead of relying on a single LLM prompt from memory. Given any research topic, four specialized AI agents and chains collaborate in real time to search the web, concurrently scrape live webpages, extract verified facts, synthesize a structured multi-section report, and critically audit the output against the collected evidence.

Features

🔍 Real-time web search using the Tavily Search API

🌐 Concurrent webpage scraping with BeautifulSoup and ThreadPoolExecutor

🤖 Multi-agent AI workflow built with LangChain, LangGraph, and Groq (openai/gpt-oss-120b)

📝 Automated structured research report generation via LCEL

📊 AI-based report evaluation & scoring comparing claims against source evidence

⚡ Real-time pipeline streaming using FastAPI Server-Sent Events (SSE)

🎨 Interactive React + Vite frontend with live step tracking and tabbed inspection (Report, Critic Feedback, Sources, Scraper Analysis)

📄 Editorial PDF export styled with Playfair Display typography via html2pdf.js

Tech Stack

Backend & Orchestration: Python, FastAPI, Uvicorn, LangChain, LangGraph, LCEL (LangChain Expression Language)

LLM & Search: Groq API (openai/gpt-oss-120b), Tavily Search API

Web Scraping: BeautifulSoup4, Requests, Concurrent ThreadPoolExecutor

Frontend: React, Vite, react-markdown, html2pdf.js

Deployment: Render (FastAPI backend) & Vercel (React frontend)

Project Workflow

User Topic
   ↓
Search Agent → Queries Tavily API & retrieves source URLs
   ↓
Concurrent Python Scraper → Fetches & cleans live pages with BeautifulSoup
   ↓
Scraper Agent → Extracts key facts, dates, figures & conflicting claims
   ↓
Writer Chain (LCEL) → Synthesizes a 7-section structured research report
   ↓
Critic Chain (LCEL) → Audits accuracy against sources & scores quality (/10)
   ↓
SSE Stream → Live UI updates + Editorial PDF Download


Installation

1. Clone the Repository

git clone https://github.com/SudarshanChakra11/thesis-mind.git
cd thesis-mind


2. Backend Setup

Create and activate a Python virtual environment:

python -m venv .venv


Windows:

.venv\Scripts\activate


Mac/Linux:

source .venv/bin/activate


Install Python dependencies:

pip install -r requirements.txt


3. Frontend Setup

Navigate to the frontend directory and install Node dependencies:

cd frontend
npm install
cd ..


Environment Variables

Create a .env file in the root directory and add your API keys:

GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
FRONTEND_URL=http://localhost:5173


(Optional) For production frontend deployment on Vercel, configure frontend/.env:

VITE_API_URL=https://your-render-backend.onrender.com


Run the Application

1. Start the FastAPI Backend (Port 8000)

uvicorn api:app --reload --port 8000


2. Start the React + Vite Frontend (Port 5173)

cd frontend
npm run dev


Open http://localhost:5173 in your browser.

Project Structure

thesis-mind/
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── agents.py
├── api.py
├── pipelines.py
├── tools.py
├── requirements.txt
├── .env
└── README.md


Key Concepts Used

Multi-Agent Systems & Role Specialization

Agentic AI Workflows & Tool Calling

LCEL (LangChain Expression Language) Pipelines

Concurrent Web Scraping & Content Sanitization

Real-Time Server-Sent Events (SSE) Streaming

Automated Fact Verification & Critic Evaluation

Full-Stack Decoupled Architecture (FastAPI + React)

Future Improvements

Add persistent research history and session memory

Integrate vector databases (RAG) for large-scale document synthesis

Multi-step iterative query refinement based on Critic feedback

Support for academic paper APIs (arXiv, Semantic Scholar)

User-selectable LLM providers and model switching

Collaborative report sharing via unique links

Author

Sudarshan Shelke 
