import json
import os
import queue
import threading

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from pipelines import run_research_pipeline

app = FastAPI(
    title="Multi-Agent AI Research System",
    telemetry={"logs": False}
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        os.getenv("FRONTEND_URL", "*"),  # Set your Vercel URL in Render env vars later
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

def sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@app.get("/api/research")
def research(topic: str):
    """Runs the pipeline in a background thread and streams progress events."""
    q: queue.Queue = queue.Queue()

    def worker():
        try:
            state = run_research_pipeline(
                topic,
                on_step=lambda step: q.put(("step", {"step": step})),
            )
            q.put((
                "result",
                {
                    "search_results": state["search_results"],
                    "scraper_analysis": state["scraper_analysis"],
                    "report": state["report"],
                    "feedback": state["feedback"],
                },
            ))
        except Exception as e:
            q.put(("error", {"message": str(e)}))
        finally:
            q.put(None)

    threading.Thread(target=worker, daemon=True).start()

    def stream():
        while True:
            item = q.get()
            if item is None:
                break
            yield sse(*item)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/api/health")
def health():
    return {"status": "ok"}