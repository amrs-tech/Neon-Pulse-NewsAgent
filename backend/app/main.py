from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .courier import CourierAgent
from .ghostwriter import DraftValidationError, GhostwriterAgent, word_count
from .graph import AgentGraph
from .models import (
    CourierResult,
    DraftRequest,
    DraftResponse,
    GeminiKeyRequest,
    LinkedInSessionRequest,
    NewsItem,
    PreparePostRequest,
    SettingsStatus,
)
from .scout import ScoutAgent
from .settings_store import SettingsStore


settings_store = SettingsStore()
scout_agent = ScoutAgent()
ghostwriter_agent = GhostwriterAgent(settings_store)
courier_agent = CourierAgent(settings_store)
agent_graph = AgentGraph(scout_agent, ghostwriter_agent, courier_agent)
logger = logging.getLogger("neon_pulse")

app = FastAPI(title="Neon-Pulse Agent API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "courier": "sync-thread-persistent-profile"}


@app.get("/api/settings", response_model=SettingsStatus)
async def get_settings() -> SettingsStatus:
    return settings_store.public_status()


@app.post("/api/settings/gemini-key", response_model=SettingsStatus)
async def save_gemini_key(payload: GeminiKeyRequest) -> SettingsStatus:
    return settings_store.save_gemini_key(payload.api_key, payload.model)


@app.post("/api/news/scout", response_model=list[NewsItem])
async def scout_news() -> list[NewsItem]:
    try:
        state = await agent_graph.scout_news()
        return state["news_items"]
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/api/drafts/generate", response_model=DraftResponse)
async def generate_draft(payload: DraftRequest) -> DraftResponse:
    try:
        state = await agent_graph.generate_draft({"selected_item": payload.news_item})
        draft = state["draft_text"]
        return DraftResponse(draft_text=draft, word_count=word_count(draft))
    except DraftValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/api/linkedin/session/setup", response_model=CourierResult)
async def setup_linkedin_session(payload: LinkedInSessionRequest) -> CourierResult:
    try:
        return await courier_agent.setup_session(payload.browser_type)
    except Exception as exc:
        logger.exception("LinkedIn session setup failed")
        raise HTTPException(status_code=502, detail=f"{type(exc).__name__}: {exc}") from exc


@app.post("/api/linkedin/prepare-post", response_model=CourierResult)
async def prepare_linkedin_post(payload: PreparePostRequest) -> CourierResult:
    try:
        return await courier_agent.prepare_post(payload.approved_text, payload.browser_type)
    except Exception as exc:
        logger.exception("LinkedIn prepare-post failed")
        raise HTTPException(status_code=502, detail=f"{type(exc).__name__}: {exc}") from exc
