import json
import os
import queue
import threading

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from pipelines import run_research_pipeline

app = FastAPI(title="Multi-Agent AI Research System")

frontend_url = os.getenv("FRONTEND_URL", "").strip().rstrip("/")
allowed_origins = ["http://localhost:5173"]
if frontend_url:
    allowed_origins.append(frontend_url)
else:
    allowed_origins.append("*")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


def sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@app.get("/")
def root():
    return {
        "service": "ThesisMind Multi-Agent AI Research System",
        "status": "running",
        "endpoints": ["/api/health", "/api/research"],
    }


@app.get("/api/research")
def research(topic: str):
    """Runs the pipeline in a background thread and streams progress events."""
    q: queue.Queue = queue.Queue()

    def worker():
        try:
            state = run_research_pipeline(
                topic,
                on_step=lambda step: q.put(("step", {"step": step})),
                on_progress=lambda partial: q.put(("progress", partial)),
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
            print(f"Pipeline error: {e}")
            q.put(("error", {"message": "Error occured, please try after some time."}))
        finally:
            q.put(None)

    threading.Thread(target=worker, daemon=True).start()

    def stream():
        while True:
            try:
                item = q.get(timeout=15)
                if item is None:
                    break
                yield sse(*item)
            except queue.Empty:
                yield ": ping\n\n"

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/api/health")
def health():
    return {"status": "ok"}