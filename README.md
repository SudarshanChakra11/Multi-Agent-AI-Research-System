# 🚀 ThesisMind — Multi-Agent AI Research System

<p align="center">
  An Autonomous AI-Powered Research Platform
  <br/>
  <strong>Search · Scrape · Analyze · Synthesize · Evaluate</strong>
</p>

---

## 📌 Overview

**ThesisMind** is a full-stack, autonomous AI research platform designed to transform complex research topics into structured, evidence-backed reports.

Built using **LangChain, LangGraph, FastAPI, Python, and React**, the system orchestrates four specialized AI agents and chains to perform web research, concurrent webpage scraping, information extraction, report generation, and AI-powered quality evaluation.

Instead of relying on a single LLM prompt, ThesisMind follows a multi-stage agentic workflow where each component has a dedicated responsibility, resulting in a more structured and verifiable research process.

## ✨ Key Features

| Feature | Description |
|:---|:---|
| 🔍 **Real-Time Web Search** | Retrieves relevant research sources using the Tavily Search API. |
| 🌐 **Concurrent Web Scraping** | Fetches and processes multiple webpages simultaneously using Python's `ThreadPoolExecutor` and BeautifulSoup. |
| 🤖 **Multi-Agent Architecture** | Coordinates specialized agents and chains using LangChain and LangGraph. |
| 📝 **Structured Report Generation** | Generates comprehensive, seven-section research reports using LCEL. |
| 📊 **AI-Powered Evaluation** | Critically evaluates generated reports against collected source evidence and assigns a quality score out of 10. |
| ⚡ **Real-Time Progress Streaming** | Streams pipeline execution updates to the frontend using FastAPI Server-Sent Events (SSE). |
| 🎨 **Interactive Dashboard** | Provides live step tracking and tabbed inspection of reports, critic feedback, sources, and scraper analysis. |
| 📄 **PDF Export** | Exports research reports as professionally styled PDFs using `html2pdf.js` and Playfair Display typography. |

## 🛠️ Tech Stack

### Backend & AI Orchestration
- Python
- FastAPI
- Uvicorn
- LangChain
- LangGraph
- LCEL (LangChain Expression Language)

### LLM & Web Search
- Groq API
- `openai/gpt-oss-120b`
- Tavily Search API

### Web Scraping & Processing
- BeautifulSoup4
- Requests
- ThreadPoolExecutor
- Concurrent Python Execution

### Frontend
- React.js
- Vite
- React Markdown
- HTML2PDF.js

### Deployment
- Render — Backend
- Vercel — Frontend

## 🧠 System Architecture & Workflow

ThesisMind follows a specialized multi-agent research pipeline in which each stage processes and passes information to the next stage.

```text
                  ┌──────────────────────┐
                  │      USER TOPIC      │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │     SEARCH AGENT     │
                  │                      │
                  │   Tavily Web Search  │
                  │   Source URL Retrieval│
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │  CONCURRENT SCRAPER  │
                  │                      │
                  │ BeautifulSoup +      │
                  │ ThreadPoolExecutor   │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │    SCRAPER AGENT     │
                  │                      │
                  │ Fact Extraction      │
                  │ Dates & Figures      │
                  │ Conflicting Claims   │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │     WRITER CHAIN     │
                  │                      │
                  │   LCEL-Based Report  │
                  │   7-Section Structure│
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │     CRITIC CHAIN     │
                  │                      │
                  │ Evidence Comparison  │
                  │ Quality Evaluation   │
                  │ Score /10            │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │    FASTAPI + SSE     │
                  │                      │
                  │ Real-Time Updates    │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │    REACT FRONTEND    │
                  │                      │
                  │ Report & Analysis    │
                  │ PDF Export           │
                  └──────────────────────┘
```

### 🔄 Pipeline Components

| Component | Responsibility |
|:---|:---|
| **1. Search Agent** | Uses Tavily to discover relevant webpages and retrieve source URLs. |
| **2. Concurrent Python Scraper** | Fetches multiple webpages concurrently, extracts page content, and cleans the retrieved text. |
| **3. Scraper Agent** | Analyzes scraped content and extracts important facts, figures, dates, and potentially conflicting claims. |
| **4. Writer Chain** | Uses LCEL to synthesize the collected research material into a structured seven-section report. |
| **5. Critic Chain** | Evaluates the report against available source evidence and provides critical feedback and a quality score. |
| **6. FastAPI + SSE** | Streams pipeline execution progress and results to the frontend in real time. |
| **7. React Frontend** | Displays the generated report and research analysis, with an option to export the report as a PDF. |

## 📂 Project Structure

```text
thesis-mind/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   │
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── agents.py
├── api.py
├── pipelines.py
├── tools.py
│
├── requirements.txt
├── .env
└── README.md
```

### Core Backend Files

- **`agents.py`** — Defines the specialized AI agents and LLM chains.
- **`api.py`** — Implements FastAPI endpoints and Server-Sent Events streaming.
- **`pipelines.py`** — Orchestrates the complete multi-agent research workflow.
- **`tools.py`** — Contains web search, webpage scraping, and supporting utility functions.

### Frontend

- **`App.jsx`** — Implements the interactive research dashboard and report interface.
- **`App.css`** — Contains application styling and layout.
- **`main.jsx`** — Frontend application entry point.

## ⚙️ Installation & Setup

Follow these steps to run ThesisMind locally.

### 1. Clone the Repository

```bash
git clone https://github.com/SudarshanChakra11/thesis-mind.git

cd thesis-mind
```

### 2. Backend Setup

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows:**

```bash
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

Install the required Python dependencies:

```bash
pip install -r requirements.txt
```

### 3. Frontend Setup

Navigate to the frontend directory and install the dependencies:

```bash
cd frontend

npm install

cd ..
```

## 🔑 Environment Variables

Create a `.env` file in the project's root directory and configure the required API keys:

```ini
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
FRONTEND_URL=http://localhost:5173
```

**For production deployment:**

If deploying the React frontend to Vercel, configure the following environment variable in your frontend environment:

```ini
VITE_API_URL=https://your-render-backend.onrender.com
```

Replace the placeholder values with your actual API keys and deployment URL.

## ▶️ Running the Application

ThesisMind requires two separate development servers.

### 1. Start the FastAPI Backend

From the project's root directory:

```bash
uvicorn api:app --reload --port 8000
```

Backend URL:

```text
http://localhost:8000
```

### 2. Start the React Frontend

Open another terminal:

```bash
cd frontend

npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

### 3. Access ThesisMind

Open your browser and navigate to:

**http://localhost:5173**

Enter a research topic and let ThesisMind execute the complete multi-agent research pipeline.

## 🖥️ Frontend Dashboard

The interactive dashboard provides dedicated sections for inspecting different stages of the research process.

| Dashboard Section | Purpose |
|:---|:---|
| **Report** | Displays the final structured research report. |
| **Critic Feedback** | Shows AI-generated evaluation, quality score, and improvement feedback. |
| **Sources** | Displays the URLs collected during web research. |
| **Scraper Analysis** | Provides insights into the extracted webpage content. |

## 💡 Key Technical Concepts

This project demonstrates practical implementation of several concepts in modern AI engineering and full-stack development.

- **Multi-Agent Systems:** Breaking complex research tasks into specialized, independently responsible components.
- **Agentic AI & Tool Calling:** Enabling LLM-powered agents to interact with external tools and APIs.
- **LLM Orchestration:** Coordinating multiple agents, chains, and processing stages into a unified workflow.
- **LCEL:** Building composable LLM pipelines using LangChain Expression Language.
- **Concurrent Programming:** Improving webpage retrieval efficiency using Python's `ThreadPoolExecutor`.
- **Web Scraping:** Extracting and sanitizing relevant information from live webpages.
- **Server-Sent Events:** Implementing real-time, server-to-client progress streaming.
- **Evidence-Based Evaluation:** Comparing generated research claims against collected source material.
- **Full-Stack Architecture:** Connecting a Python-based AI backend with a React frontend through REST APIs and SSE.

## 🚀 Future Improvements

Potential enhancements to make ThesisMind more scalable, intelligent, and suitable for academic research:

- [ ] Persistent research history and session memory.
- [ ] Vector database integration for large-scale document retrieval and RAG.
- [ ] Iterative research refinement based on Critic Agent feedback.
- [ ] Integration with academic research APIs such as arXiv and Semantic Scholar.
- [ ] User-selectable LLM providers and model switching.
- [ ] Collaborative research reports with shareable links.

## 👨‍💻 Author

**Sudarshan Shelke**

AI & Data Science | Software Development | Agentic AI

[GitHub Profile](https://github.com/SudarshanChakra11) · [LinkedIn Profile](https://www.linkedin.com/in/sudarshan-shelke-41493b248/)

---

<p align="center">
  <strong>ThesisMind — Turning Research Topics into Evidence-Backed Intelligence.</strong>
  <br/>
  Built with Python, LangChain, FastAPI & React.
</p>
