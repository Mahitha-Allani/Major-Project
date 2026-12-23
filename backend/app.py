from __future__ import annotations

from typing import Any, Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from knowledge import LANGUAGE_PACKS, SCENARIOS
from recommender import Recommender

app = FastAPI(title="ReplyBridge API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

recommender = Recommender()


class HistoryTurn(BaseModel):
    speaker: Literal["partner", "user"] = "partner"
    text: str = Field(max_length=500)


class SuggestRequest(BaseModel):
    text: str = Field(min_length=1, max_length=600)
    mode: Literal["aac", "meeting", "networking", "language"] = "aac"
    tone: str = "all"
    language: str = "es"
    history: list[HistoryTurn] = Field(default_factory=list)
    count: int = Field(default=5, ge=1, le=8)


class FeedbackRequest(BaseModel):
    reply: str = Field(min_length=1, max_length=300)


class CustomPhrase(BaseModel):
    cue: str = Field(min_length=1, max_length=200)
    reply: str = Field(min_length=1, max_length=240)
    tone: str = "Polite"


class ProfilePayload(BaseModel):
    name: str = ""
    drink_preferences: str = ""
    food_preferences: str = ""
    comfort_medical: str = ""
    daily_routine: str = ""
    emergency_contact: str = ""
    communication_style: str = ""
    quick_needs: list[str] = Field(default_factory=list)
    custom_phrases: list[CustomPhrase] = Field(default_factory=list)


@app.get("/api/status")
def status() -> dict[str, Any]:
    return {
        "mode": recommender.mode,
        "pairs": len(recommender.pairs),
        "model_loaded": recommender.model is not None,
        "profile_entries": len(recommender.profile_entries),
        "languages": [
            {"code": code, "name": pack["name"], "locale": pack["locale"]}
            for code, pack in LANGUAGE_PACKS.items()
        ],
    }


@app.get("/api/scenarios")
def scenarios() -> dict[str, list[str]]:
    return SCENARIOS


@app.get("/api/conversations/random")
def random_conversation() -> dict[str, str]:
    return recommender.random_scenario()


@app.get("/api/profile")
def get_profile() -> dict[str, Any]:
    return recommender.profile


@app.put("/api/profile")
def update_profile(payload: ProfilePayload) -> dict[str, Any]:
    saved = recommender.save_profile(payload.model_dump())
    return {"profile": saved, "profile_entries": len(recommender.profile_entries)}


@app.post("/api/suggest")
def suggest(req: SuggestRequest) -> dict[str, Any]:
    history = [turn.model_dump() for turn in req.history]
    return recommender.suggest(
        heard=req.text,
        mode=req.mode,
        tone=req.tone,
        language=req.language,
        history=history,
        count=req.count,
    )


@app.post("/api/feedback")
def feedback(req: FeedbackRequest) -> dict[str, str]:
    recommender.record_feedback(req.reply)
    return {"status": "ok"}
