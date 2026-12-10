import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import html2pdf from "html2pdf.js";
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

const STACK = ["LangChain agents", "Groq · gpt-oss-20b", "BeautifulSoup scraper", "FastAPI streaming", "React + Vite"];

const STORAGE_KEY = "thesismind_sessions_v1";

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
  const [sessions, setSessions] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    } catch {
      return [];
    }
  });
  const [activeSessionId, setActiveSessionId] = useState(null);

  const esRef = useRef(null);
  const resultsRef = useRef(null);
  const reportPdfRef = useRef(null);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions));
    } catch (err) {
      console.error("Failed to save sessions:", err);
    }
  }, [sessions]);

  const start = () => {
    if (!topic.trim() || loading) return;
    const currentTopic = topic.trim();
    setLoading(true);
    setError("");
    setResult(null);
    setActiveSessionId(null);
    setCurrentStep(1);
    setTab("Report");

    const API_BASE = (import.meta.env.VITE_API_URL || "").trim().replace(/\/+$/, "");
    const es = new EventSource(`${API_BASE}/api/research?topic=${encodeURIComponent(currentTopic)}`);
    esRef.current = es;

    let hasScrolled = false;

    es.addEventListener("step", (e) => setCurrentStep(JSON.parse(e.data).step));

    es.addEventListener("progress", (e) => {
      const partial = JSON.parse(e.data);
      setResult((prev) => ({ ...(prev || {}), ...partial }));
      if (!hasScrolled) {
        hasScrolled = true;
        setTimeout(() => resultsRef.current?.scrollIntoView({ behavior: "smooth" }), 100);
      }
    });

    es.addEventListener("result", (e) => {
      const finalData = JSON.parse(e.data);
      const sessionId = crypto.randomUUID();

      setResult(finalData);
      setActiveSessionId(sessionId);
      setCurrentStep(6);
      setLoading(false);
      es.close();

      setSessions((prev) => [
        {
          id: sessionId,
          topic: currentTopic,
          createdAt: new Date().toISOString(),
          data: finalData,
        },
        ...prev.slice(0, 19),
      ]);
    });

    es.addEventListener("error", (e) => {
      if (e.data) {
        console.error("Research pipeline error:", e.data);
      }
      setError("Error occured, please try after some time.");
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

  const loadSession = (session) => {
    if (loading) return;
    setTopic(session.topic);
    setResult(session.data);
    setActiveSessionId(session.id);
    setCurrentStep(6);
    setTab("Report");
    setError("");
    setTimeout(() => resultsRef.current?.scrollIntoView({ behavior: "smooth" }), 100);
  };

  const deleteSession = (e, id) => {
    e.stopPropagation();
    setSessions((prev) => prev.filter((s) => s.id !== id));
    if (activeSessionId === id) {
      setActiveSessionId(null);
      setResult(null);
      setCurrentStep(0);
    }
  };

  const clearAllSessions = () => {
    setSessions([]);
    setActiveSessionId(null);
  };

  const download = async () => {
    if (document.fonts?.ready) {
      await document.fonts.ready;
    }

    const cleanTopic = topic.trim() || "Research Report";
    const filename = `${cleanTopic.replace(/\s+/g, "_")}.pdf`;
    const generatedDate = new Date().toLocaleDateString("en-US", {
      year: "numeric",
      month: "long",
      day: "numeric",
    });

    const wrapper = document.createElement("div");
    wrapper.className = "pdf-editorial-doc";

    wrapper.innerHTML = `
      <style>
        .pdf-editorial-doc {
          font-family: 'Playfair Display', Georgia, 'Times New Roman', serif;
          color: #1a1a1a;
          background-color: #ffffff;
          padding: 10px 18px;
          line-height: 1.75;
          font-size: 11.5pt;
        }
        .pdf-header {
          margin-bottom: 24px;
        }
        .pdf-kicker {
          font-size: 9pt;
          letter-spacing: 0.18em;
          text-transform: uppercase;
          color: #7a746c;
          margin: 0 0 6px 0;
          font-weight: 600;
        }
        .pdf-main-title {
          font-size: 24pt;
          font-weight: 700;
          text-transform: uppercase;
          letter-spacing: 0.03em;
          color: #111111;
          margin: 0 0 6px 0;
          line-height: 1.15;
        }
        .pdf-subtitle {
          font-size: 14pt;
          font-weight: 400;
          color: #3a3632;
          margin: 0 0 18px 0;
          line-height: 1.35;
        }
        .pdf-bronze-rule {
          height: 3px;
          background-color: #c49a6c;
          border: none;
          margin: 0 0 24px 0;
        }
        .pdf-body h1 {
          display: none;
        }
        .pdf-body h2 {
          font-size: 14.5pt;
          font-weight: 700;
          color: #111111;
          margin: 26px 0 10px 0;
          padding-left: 12px;
          border-left: 3.5px solid #c49a6c;
          border-bottom: 1px solid #ece3d7;
          padding-bottom: 5px;
          letter-spacing: 0.01em;
          page-break-after: avoid;
        }
        .pdf-body h3 {
          font-size: 12.5pt;
          font-weight: 700;
          color: #5c4326;
          margin: 18px 0 8px 0;
          page-break-after: avoid;
        }
        .pdf-body p {
          text-align: justify;
          text-justify: inter-word;
          margin: 0 0 13px 0;
          color: #222222;
        }
        .pdf-body ul, .pdf-body ol {
          margin: 8px 0 16px 0;
          padding-left: 22px;
        }
        .pdf-body ul {
          list-style-type: disc;
        }
        .pdf-body li {
          text-align: justify;
          margin-bottom: 7px;
          color: #222222;
          padding-left: 4px;
        }
        .pdf-body li::marker {
          color: #c49a6c;
          font-weight: bold;
        }
        .pdf-body strong {
          font-weight: 700;
          color: #111111;
        }
        .pdf-body a {
          color: #8c6239;
          text-decoration: underline;
          word-break: break-all;
        }
        .pdf-body blockquote {
          margin: 16px 0;
          padding: 10px 16px;
          background-color: #faf7f2;
          border-left: 3px solid #c49a6c;
          font-style: italic;
          color: #3d3832;
        }
        .pdf-footer-rule {
          height: 2.5px;
          background-color: #c49a6c;
          border: none;
          margin: 30px 0 10px 0;
        }
        .pdf-footer-note {
          font-size: 8.5pt;
          color: #7a746c;
          text-align: right;
          letter-spacing: 0.06em;
          text-transform: uppercase;
        }
      </style>

      <header class="pdf-header">
        <p class="pdf-kicker">THESISMIND &middot; MULTI-AGENT RESEARCH DOSSIER</p>
        <h1 class="pdf-main-title">RESEARCH REPORT</h1>
        <p class="pdf-subtitle">${cleanTopic}</p>
        <hr class="pdf-bronze-rule" />
      </header>

      <main class="pdf-body">
        ${reportPdfRef.current?.innerHTML || ""}
      </main>

      <hr class="pdf-footer-rule" />
      <div class="pdf-footer-note">Generated on ${generatedDate} &middot; ${urls.length} Verified Sources</div>
    `;

    const options = {
      margin: [16, 16, 16, 16],
      filename,
      image: { type: "jpeg", quality: 0.98 },
      html2canvas: { scale: 2, useCORS: true, letterRendering: true },
      jsPDF: { unit: "mm", format: "a4", orientation: "portrait" },
      pagebreak: { mode: ["avoid-all", "css", "legacy"] },
    };

    html2pdf().set(options).from(wrapper).save();
  };

  const urls = result ? extractUrls(result.search_results) : [];
  const words = result?.report ? result.report.split(/\s+/).length : 0;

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
            Results stream progressively as each agent finishes its stage.
          </p>
          {error && <div className="error" role="alert">{error}</div>}

          {sessions.length > 0 && (
            <div className="history-box">
              <div className="history-header">
                <span className="field-label">Recent Sessions ({sessions.length})</span>
                <button
                  type="button"
                  className="clear-history"
                  onClick={clearAllSessions}
                  disabled={loading}
                >
                  Clear all
                </button>
              </div>
              <ul className="history-list">
                {sessions.map((s) => (
                  <li
                    key={s.id}
                    className={`history-item ${activeSessionId === s.id ? "active" : ""}`}
                    onClick={() => loadSession(s)}
                  >
                    <div className="history-meta">
                      <strong>{s.topic}</strong>
                      <small>
                        {new Date(s.createdAt).toLocaleDateString()} ·{" "}
                        {new Date(s.createdAt).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                      </small>
                    </div>
                    <button
                      type="button"
                      className="delete-session"
                      onClick={(e) => deleteSession(e, s.id)}
                      aria-label={`Delete ${s.topic}`}
                    >
                      ✕
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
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
            <button className="download" onClick={download}>Download report (.pdf)</button>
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

          <div ref={reportPdfRef} style={{ display: "none" }}>
            <ReactMarkdown>{result.report}</ReactMarkdown>
          </div>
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