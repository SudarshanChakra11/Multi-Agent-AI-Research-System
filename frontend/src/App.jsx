import { useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";

// Each card covers one or more backend steps (see notify(n) in pipelines.py)
const AGENTS = [
  { name: "Search Agent", desc: "Gathers recent web information and source URLs", steps: [1, 2] },
  { name: "Scraper Agent", desc: "Opens every source page and extracts the facts", steps: [3, 3] },
  { name: "Writer Chain", desc: "Turns the evidence into a structured report", steps: [4, 4] },
  { name: "Critic Chain", desc: "Checks the report against the sources and scores it", steps: [5, 5] },
];

const TABS = ["Report", "Critic Feedback", "Sources", "Scraper Analysis"];

const EXAMPLES = [
  "Quantum computing breakthroughs in 2026",
  "Solid-state battery commercialisation",
  "State of open-source LLMs",
];

const FEATURES = [
  { title: "Grounded in real pages", text: "Reports are written from content scraped off live web pages, not from model memory. Every source URL is kept." },
  { title: "Reviewed before you read it", text: "A separate critic agent compares the report with the research and flags unsupported claims and weak references." },
  { title: "Transparent by design", text: "Open the Sources and Scraper Analysis tabs to see exactly what the report was built from." },
];

const STACK = ["LangChain agents", "Groq · gpt-oss-120b", "BeautifulSoup scraper", "FastAPI streaming", "React + Vite"];

function extractUrls(text = "") {
  const found = [...text.matchAll(/URL:\s*(https?:\/\/[^\s]+)/g)].map((m) =>
    m[1].replace(/[.,;)]+$/, "")
  );
  return [...new Set(found)];
}

function statusOf(agent, currentStep) {
  const [first, last] = agent.steps;
  if (currentStep > last) return "done";
  if (currentStep >= first) return "running";
  return "waiting";
}

export default function App() {
  const [topic, setTopic] = useState("");
  const [currentStep, setCurrentStep] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [tab, setTab] = useState("Report");
  const esRef = useRef(null);
  const resultsRef = useRef(null);

  const start = () => {
    if (!topic.trim() || loading) return;
    setLoading(true);
    setError("");
    setResult(null);
    setCurrentStep(1);
    setTab("Report");

    const API_BASE = import.meta.env.VITE_API_URL || "";
    const es = new EventSource(`${API_BASE}/api/research?topic=${encodeURIComponent(topic.trim())}`);
    esRef.current = es;

    es.addEventListener("step", (e) => setCurrentStep(JSON.parse(e.data).step));

    es.addEventListener("result", (e) => {
      setResult(JSON.parse(e.data));
      setCurrentStep(6);
      setLoading(false);
      es.close();
      setTimeout(() => resultsRef.current?.scrollIntoView({ behavior: "smooth" }), 100);
    });

    es.addEventListener("error", (e) => {
      setError(
        e.data
          ? JSON.parse(e.data).message
          : "Lost connection to the backend. Check that uvicorn is running on port 8000."
      );
      setLoading(false);
      setCurrentStep(0);
      es.close();
    });
  };

  const cancel = () => {
    esRef.current?.close();
    setLoading(false);
    setCurrentStep(0);
  };

  const download = () => {
    const blob = new Blob([result.report], { type: "text/markdown" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `${topic.trim().replace(/\s+/g, "_") || "report"}.md`;
    a.click();
    URL.revokeObjectURL(a.href);
  };

  const urls = result ? extractUrls(result.search_results) : [];
  const words = result ? result.report.split(/\s+/).length : 0;

  return (
    <div className="page">
      <div className="glow" aria-hidden="true" />

      <header className="hero">
        <p className="kicker">Multi-agent AI system</p>
        <h1>
          Thesis<span>Mind</span>
        </h1>
        <p className="lead">
          Four specialised AI agents collaborate to search, scrape, write and
          critique, and hand you a sourced research report on any topic.
        </p>
      </header>

      <main className="workspace">
        <section className="panel-left">
          <label htmlFor="topic" className="field-label">Research topic</label>
          <textarea
            id="topic"
            rows={3}
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                start();
              }
            }}
            placeholder="e.g. Quantum computing breakthroughs in 2026"
            disabled={loading}
          />
          <div className="chips">
            {EXAMPLES.map((ex) => (
              <button key={ex} className="chip" disabled={loading} onClick={() => setTopic(ex)}>
                {ex}
              </button>
            ))}
          </div>

          {loading ? (
            <button className="run cancel" onClick={cancel}>Cancel run</button>
          ) : (
            <button className="run" onClick={start} disabled={!topic.trim()}>
              ⚡ Run research pipeline
            </button>
          )}
          <p className="note">
            A full run usually takes one to three minutes, depending on how many pages are scraped.
          </p>
          {error && <div className="error" role="alert">{error}</div>}
        </section>

        <section className="panel-right">
          <h2>Pipeline</h2>
          <ol className="agents">
            {AGENTS.map((a, i) => {
              const s = statusOf(a, currentStep);
              return (
                <li key={a.name} className={`agent ${s}`}>
                  <span className="idx">{String(i + 1).padStart(2, "0")}</span>
                  <div>
                    <h3>{a.name}</h3>
                    <p>{a.desc}</p>
                  </div>
                  <span className="status">{s}</span>
                </li>
              );
            })}
          </ol>
        </section>
      </main>

      {result && (
        <section className="results" ref={resultsRef}>
          <div className="stats">
            <div><strong>{urls.length}</strong> sources found</div>
            <div><strong>{words.toLocaleString()}</strong> words in report</div>
            <button className="download" onClick={download}>Download report (.md)</button>
          </div>

          <div className="tabs" role="tablist">
            {TABS.map((t) => (
              <button
                key={t}
                role="tab"
                aria-selected={t === tab}
                className={t === tab ? "tab active" : "tab"}
                onClick={() => setTab(t)}
              >
                {t}
              </button>
            ))}
          </div>

          <article className="doc">
            {tab === "Report" && <ReactMarkdown>{result.report}</ReactMarkdown>}
            {tab === "Critic Feedback" && <ReactMarkdown>{result.feedback}</ReactMarkdown>}
            {tab === "Scraper Analysis" && <ReactMarkdown>{result.scraper_analysis}</ReactMarkdown>}
            {tab === "Sources" && (
              <ul>
                {urls.length === 0 && <li>No URLs found.</li>}
                {urls.map((u) => (
                  <li key={u}><a href={u} target="_blank" rel="noreferrer">{u}</a></li>
                ))}
              </ul>
            )}
          </article>
        </section>
      )}

      <section className="about">
        <h2>How ThesisMind works</h2>
        <p className="about-lead">
          Instead of asking one model to answer from memory, ThesisMind splits
          the job between agents that each do one thing well, then checks the
          result before showing it to you.
        </p>
        <div className="features">
          {FEATURES.map((f) => (
            <div key={f.title} className="feature">
              <h3>{f.title}</h3>
              <p>{f.text}</p>
            </div>
          ))}
        </div>
        <div className="stack">
          {STACK.map((s) => <span key={s}>{s}</span>)}
        </div>
      </section>

      <footer>ThesisMind · Multi-Agent AI Research System</footer>
    </div>
  );
}