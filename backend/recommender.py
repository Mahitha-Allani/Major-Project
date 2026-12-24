"""Hybrid semantic, tone-aware, multi-mode conversational reply recommender with personal RAG."""
from __future__ import annotations

import ast
import json
import random
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

import numpy as np

from knowledge import (
    AAC_SAMPLES,
    DEFAULT_PROFILE,
    LANGUAGE_PACKS,
    MEETING_PACK,
    NETWORKING_PACK,
    analyze_utterance,
    classify_reply_tone,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
PROFILE_PATH = DATA_DIR / "profile.json"
FEEDBACK_PATH = DATA_DIR / "feedback.json"
CACHE_META_PATH = DATA_DIR / "aac_pairs_cache.json"
CACHE_EMB_PATH = DATA_DIR / "aac_embeddings_cache.npy"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def as_list(value: Any) -> list[str]:
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.startswith("["):
            try:
                parsed = ast.literal_eval(stripped)
                return [str(x) for x in parsed] if isinstance(parsed, (list, tuple)) else [stripped]
            except Exception:
                return [stripped]
        return [stripped] if stripped else []
    return [str(x) for x in (value or [])]


def load_aac_pairs() -> list[dict[str, str]]:
    """Extract clean (partner utterance, AAC reply, scene) rows from English AACConversations."""
    from datasets import DownloadConfig, load_dataset

    # Try local Hugging Face cache first without mutating global HF_HUB_OFFLINE env vars
    # (mutating HF_HUB_OFFLINE after import prevents collaborators from downloading online).
    try:
        data = load_dataset(
            "willwade/AACConversations",
            split="train",
            download_config=DownloadConfig(local_files_only=True),
        )
    except Exception:
        data = load_dataset("willwade/AACConversations", split="train")

    seen: set[tuple[str, str]] = set()
    pairs: list[dict[str, str]] = []

    for row in data:
        if not str(row.get("language_code", "")).startswith("en"):
            continue
        speakers = as_list(row.get("context_speakers"))
        said = as_list(row.get("context_utterances"))
        reply = str(row.get("utterance_intended") or row.get("utterance") or "").strip()
        current_speaker = str(row.get("speaker") or "").strip().lower()
        if not speakers or not said or not reply:
            continue
        partner_speaker = str(speakers[-1]).strip().lower()
        if partner_speaker == current_speaker:
            continue
        partner_text = str(said[-1]).strip()
        if len(partner_text) < 2 or len(reply) < 2 or len(reply) > 160:
            continue
        key = (partner_text.lower(), reply.lower())
        if key in seen:
            continue
        seen.add(key)
        scene = str(row.get("scene") or "Everyday conversation").strip()
        if len(scene) > 72:
            scene = scene[:69].rstrip() + "..."
        pairs.append({"partner": partner_text, "reply": reply, "scene": scene})

    if not pairs:
        raise ValueError("No English pairs found in dataset")
    pairs.sort(key=lambda p: (p["partner"].lower(), p["reply"].lower()))
    return pairs


def _cosine_top_k(query_vec: np.ndarray, matrix: np.ndarray, top_k: int = 30) -> list[tuple[int, float]]:
    if matrix.size == 0:
        return []
    scores = matrix @ query_vec
    k = min(top_k, len(scores))
    idx = np.argpartition(scores, -k)[-k:]
    ranked = sorted(((int(i), float(scores[i])) for i in idx), key=lambda x: x[1], reverse=True)
    return ranked


def _string_similarity(a: str, b: str) -> float:
    a_low, b_low = a.lower(), b.lower()
    ratio = SequenceMatcher(None, a_low, b_low).ratio()
    a_tokens = set(a_low.replace("?", "").replace(",", "").split())
    b_tokens = set(b_low.replace("?", "").replace(",", "").split())
    if a_tokens and b_tokens:
        overlap = len(a_tokens & b_tokens) / max(len(a_tokens | b_tokens), 1)
        return 0.55 * ratio + 0.45 * overlap
    return ratio


class Recommender:
    def __init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.model = None
        self.mode = "samples"
        self.pairs: list[dict[str, str]] = [
            {"partner": p, "reply": r, "scene": s} for p, r, s in AAC_SAMPLES
        ]
        self.pair_emb = np.empty((0, 0), dtype=np.float32)

        self.profile: dict[str, Any] = self._load_profile()
        self.feedback: dict[str, int] = self._load_feedback()

        self.profile_entries: list[dict[str, str]] = []
        self.profile_emb = np.empty((0, 0), dtype=np.float32)

        self.meeting_emb = np.empty((0, 0), dtype=np.float32)
        self.networking_emb = np.empty((0, 0), dtype=np.float32)
        self.language_embs: dict[str, np.ndarray] = {}

        self._init_semantic_engine()
        self._rebuild_profile_index()

    def _load_profile(self) -> dict[str, Any]:
        if PROFILE_PATH.exists():
            try:
                loaded = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
                merged = dict(DEFAULT_PROFILE)
                merged.update(loaded)
                return merged
            except Exception:
                pass
        PROFILE_PATH.write_text(json.dumps(DEFAULT_PROFILE, indent=2, ensure_ascii=False), encoding="utf-8")
        return dict(DEFAULT_PROFILE)

    def save_profile(self, payload: dict[str, Any]) -> dict[str, Any]:
        merged = dict(DEFAULT_PROFILE)
        merged.update(payload)
        # Keep custom_phrases clean
        phrases = []
        for item in merged.get("custom_phrases", []):
            if isinstance(item, dict) and item.get("cue", "").strip() and item.get("reply", "").strip():
                phrases.append({
                    "cue": item["cue"].strip(),
                    "reply": item["reply"].strip(),
                    "tone": (item.get("tone") or "Polite").strip(),
                })
        merged["custom_phrases"] = phrases[:60]
        merged["quick_needs"] = [
            str(x).strip() for x in (merged.get("quick_needs") or DEFAULT_PROFILE["quick_needs"]) if str(x).strip()
        ][:10]
        self.profile = merged
        PROFILE_PATH.write_text(json.dumps(self.profile, indent=2, ensure_ascii=False), encoding="utf-8")
        self._rebuild_profile_index()
        return self.profile

    def _load_feedback(self) -> dict[str, int]:
        if FEEDBACK_PATH.exists():
            try:
                data = json.loads(FEEDBACK_PATH.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    return {str(k): int(v) for k, v in data.items()}
            except Exception:
                pass
        return {}

    def record_feedback(self, reply_text: str) -> None:
        key = reply_text.strip().lower()
        if not key:
            return
        self.feedback[key] = self.feedback.get(key, 0) + 1
        FEEDBACK_PATH.write_text(json.dumps(self.feedback, indent=2, ensure_ascii=False), encoding="utf-8")

    def _encode_texts(self, texts: list[str], batch_size: int = 128) -> np.ndarray:
        if not self.model or not texts:
            return np.empty((0, 0), dtype=np.float32)
        emb = self.model.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return emb.astype(np.float32)

    def _init_semantic_engine(self) -> None:
        try:
            from sentence_transformers import SentenceTransformer

            try:
                self.model = SentenceTransformer(MODEL_NAME, local_files_only=True)
            except Exception:
                self.model = SentenceTransformer(MODEL_NAME)

            # Encode curated Everyday mode packs immediately (very fast)
            self.meeting_emb = self._encode_texts([x["cue"] for x in MEETING_PACK])
            self.networking_emb = self._encode_texts([x["cue"] for x in NETWORKING_PACK])
            for code, pack in LANGUAGE_PACKS.items():
                self.language_embs[code] = self._encode_texts([x["cue"] for x in pack["entries"]])

            # Load cached dataset embeddings if available
            if CACHE_META_PATH.exists() and CACHE_EMB_PATH.exists():
                cached_pairs = json.loads(CACHE_META_PATH.read_text(encoding="utf-8"))
                cached_emb = np.load(CACHE_EMB_PATH)
                if len(cached_pairs) == len(cached_emb) and len(cached_pairs) > 0:
                    self.pairs = cached_pairs
                    self.pair_emb = cached_emb.astype(np.float32)
                    self.mode = "dataset"
                    print(f"Loaded cached index: {len(self.pairs)} AAC pairs.")
                    return

            # Build fresh dataset index from AACConversations
            dataset_pairs = load_aac_pairs()
            self.pairs = dataset_pairs
            # Add built-in AAC samples too so everyday phrasing feels crisp
            seen = {(p["partner"].lower(), p["reply"].lower()) for p in self.pairs}
            for p, r, s in AAC_SAMPLES:
                if (p.lower(), r.lower()) not in seen:
                    self.pairs.append({"partner": p, "reply": r, "scene": s})
            print(f"Encoding {len(self.pairs)} AAC conversation pairs (cached for next run)...")
            self.pair_emb = self._encode_texts([p["partner"] for p in self.pairs], batch_size=128)
            CACHE_META_PATH.write_text(json.dumps(self.pairs, ensure_ascii=False), encoding="utf-8")
            np.save(CACHE_EMB_PATH, self.pair_emb)
            self.mode = "dataset"
            print(f"Ready with {len(self.pairs)} AAC conversation pairs.")
        except Exception as error:
            print(f"Using built-in samples fallback ({error})")
            print(
                "To enable the full dataset, run: "
                "pip install -r requirements.txt  &&  hf auth login  "
                "(after accepting dataset terms if prompted at "
                "https://huggingface.co/datasets/willwade/AACConversations)"
            )
            self.mode = "samples"
            if self.model is not None:
                self.pair_emb = self._encode_texts([p["partner"] for p in self.pairs])

    def _rebuild_profile_index(self) -> None:
        entries: list[dict[str, str]] = []
        p = self.profile

        for item in p.get("custom_phrases", []):
            entries.append({
                "cue": item["cue"],
                "reply": item["reply"],
                "tone": item.get("tone", "Polite"),
                "reason": "Saved custom phrase",
            })

        # Synthesize RAG retrieval entries from structured caregiver profile fields
        if p.get("drink_preferences"):
            entries.append({
                "cue": "Do you want coffee tea water or something to drink beverage thirsty?",
                "reply": f"For drinks, I prefer: {p['drink_preferences']}",
                "tone": "Polite",
                "reason": "From your drink preferences",
            })
        if p.get("food_preferences"):
            entries.append({
                "cue": "What would you like to eat lunch dinner breakfast hungry meal allergy food?",
                "reply": f"For food: {p['food_preferences']}",
                "tone": "Polite",
                "reason": "From your food preferences",
            })
        if p.get("comfort_medical"):
            entries.append({
                "cue": "Are you feeling pain discomfort cold warm tired doctor medical needs?",
                "reply": p["comfort_medical"],
                "tone": "Direct",
                "reason": "From your comfort & medical notes",
            })
        if p.get("daily_routine"):
            entries.append({
                "cue": "When is your medicine schedule daily routine walk rest dinner appointment?",
                "reply": p["daily_routine"],
                "tone": "Direct",
                "reason": "From your daily routine",
            })
        if p.get("emergency_contact"):
            entries.append({
                "cue": "Who should I call contact caregiver family emergency phone?",
                "reply": p["emergency_contact"],
                "tone": "Direct",
                "reason": "From your emergency contact",
            })

        self.profile_entries = entries
        if self.model and entries:
            self.profile_emb = self._encode_texts([e["cue"] for e in entries])
        else:
            self.profile_emb = np.empty((0, 0), dtype=np.float32)

    def _query_vec(self, text: str) -> np.ndarray | None:
        if not self.model:
            return None
        return self._encode_texts([text])[0]

    def _boost_for_feedback(self, reply_text: str) -> float:
        count = self.feedback.get(reply_text.strip().lower(), 0)
        return min(0.08, count * 0.015)

    def _rank_list(self, query_text: str, cues: list[str], emb: np.ndarray, top_k: int = 8) -> list[tuple[int, float]]:
        q_vec = self._query_vec(query_text)
        if q_vec is not None and emb.size > 0:
            return _cosine_top_k(q_vec, emb, top_k=top_k)
        scored = [(i, _string_similarity(query_text, c)) for i, c in enumerate(cues)]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def random_scenario(self) -> dict[str, str]:
        row = random.choice(self.pairs)
        return {
            "partner": row["partner"],
            "reply": row["reply"],
            "scene": row.get("scene", "Everyday conversation"),
        }

    def suggest(
        self,
        heard: str,
        mode: str = "aac",
        tone: str = "all",
        language: str = "es",
        history: list[dict[str, str]] | None = None,
        count: int = 5,
    ) -> dict[str, Any]:
        clean = heard.strip()
        analysis = analyze_utterance(clean)

        # Blend slight previous-turn context if present
        context_text = clean
        if history:
            last_turns = [h.get("text", "").strip() for h in history[-2:] if h.get("text", "").strip()]
            if last_turns:
                context_text = f"{clean} ({' '.join(last_turns)})"

        if mode == "meeting":
            return self._suggest_pack(clean, context_text, MEETING_PACK, self.meeting_emb, analysis, tone, count, "Meeting Co-Pilot")
        if mode == "networking":
            return self._suggest_pack(clean, context_text, NETWORKING_PACK, self.networking_emb, analysis, tone, count, "Networking Wingman")
        if mode == "language":
            return self._suggest_language(clean, language, analysis)

        # Default: AAC & Assistive Mode (Profile RAG + AACConversations semantic index + Tone ranking)
        candidates: list[dict[str, Any]] = []
        seen_replies: set[str] = set()

        def add_candidate(item: dict[str, Any]) -> None:
            key = item["text"].strip().lower()
            if not key or key in seen_replies:
                return
            seen_replies.add(key)
            candidates.append(item)

        # 1) Personal Profile RAG matches (surface prominently if strong semantic match)
        if self.profile_entries:
            profile_hits = self._rank_list(
                clean, [e["cue"] for e in self.profile_entries], self.profile_emb, top_k=4
            )
            for idx, score in profile_hits:
                if score >= 0.44:
                    entry = self.profile_entries[idx]
                    add_candidate({
                        "text": entry["reply"],
                        "tone": entry["tone"],
                        "source": "profile",
                        "reason": entry["reason"],
                        "score": round(min(1.0, score + 0.08 + self._boost_for_feedback(entry["reply"])), 3),
                    })

        # 2) Semantic search over AACConversations (or built-in samples fallback)
        if self.pair_emb.size > 0 and self.model:
            q_vec = self._query_vec(context_text)
            hits = _cosine_top_k(q_vec, self.pair_emb, top_k=55) if q_vec is not None else []
        else:
            hits = self._rank_list(context_text, [p["partner"] for p in self.pairs], np.empty((0, 0)), top_k=30)

        for idx, score in hits:
            row = self.pairs[idx]
            reply_text = row["reply"]
            reply_tone = classify_reply_tone(reply_text)
            scene = row.get("scene", "Everyday conversation")
            adjusted = min(1.0, score + self._boost_for_feedback(reply_text))
            add_candidate({
                "text": reply_text,
                "tone": reply_tone,
                "source": "dataset" if self.mode == "dataset" else "samples",
                "reason": f"Similar exchange · {scene}",
                "score": round(adjusted, 3),
            })

        # 3) Also include helpful curated tone-diverse sample replies if very strong match
        sample_hits = self._rank_list(clean, [s[0] for s in AAC_SAMPLES], np.empty((0, 0)), top_k=6)
        for idx, score in sample_hits:
            if score >= 0.52:
                _, reply_text, scene = AAC_SAMPLES[idx]
                add_candidate({
                    "text": reply_text,
                    "tone": classify_reply_tone(reply_text),
                    "source": "samples",
                    "reason": f"Quick phrase · {scene}",
                    "score": round(min(1.0, score + 0.03), 3),
                })

        # Apply optional tone filter (prefer matching tone, fall back gracefully if too few)
        tone_norm = tone.strip().lower()
        if tone_norm and tone_norm != "all":
            matching = [c for c in candidates if c["tone"].lower() == tone_norm]
            others = [c for c in candidates if c["tone"].lower() != tone_norm]
            ordered = sorted(matching, key=lambda x: x["score"], reverse=True) + sorted(
                others, key=lambda x: x["score"], reverse=True
            )
        else:
            # Keep top profile RAG hits pinned near top, sort remaining by score
            profile_hits_top = [c for c in candidates if c["source"] == "profile"][:2]
            rest = [c for c in candidates if c not in profile_hits_top]
            rest.sort(key=lambda x: x["score"], reverse=True)
            ordered = profile_hits_top + rest

        # Offer lightweight follow-up questions to keep conversation flowing
        followups = self._build_aac_followups(analysis)

        return {
            "heard": clean,
            "mode": "aac",
            "analysis": analysis,
            "replies": ordered[:count],
            "followups": followups,
            "engine": "semantic+dataset+rag" if self.mode == "dataset" else "samples+rag",
        }

    def _suggest_pack(
        self,
        clean: str,
        context_text: str,
        pack: list[dict[str, Any]],
        emb: np.ndarray,
        analysis: dict[str, Any],
        tone: str,
        count: int,
        label: str,
    ) -> dict[str, Any]:
        hits = self._rank_list(context_text, [x["cue"] for x in pack], emb, top_k=3)
        replies: list[dict[str, Any]] = []
        followups: list[str] = []
        seen: set[str] = set()

        for rank_idx, (idx, score) in enumerate(hits):
            entry = pack[idx]
            for r in entry["replies"]:
                key = r["text"].lower()
                if key in seen:
                    continue
                seen.add(key)
                replies.append({
                    "text": r["text"],
                    "tone": r["tone"],
                    "source": "pack",
                    "reason": r.get("reason", f"{label} suggestion"),
                    "score": round(min(1.0, max(0.35, score - rank_idx * 0.08)), 3),
                })
            for f in entry.get("followups", []):
                if f not in followups:
                    followups.append(f)

        tone_norm = tone.strip().lower()
        if tone_norm and tone_norm != "all":
            matching = [r for r in replies if r["tone"].lower() == tone_norm]
            others = [r for r in replies if r["tone"].lower() != tone_norm]
            replies = matching + others

        return {
            "heard": clean,
            "mode": "meeting" if pack is MEETING_PACK else "networking",
            "analysis": analysis,
            "replies": replies[: max(count, 4)],
            "followups": followups[:3],
            "engine": "semantic+pack" if self.model else "samples+pack",
        }

    def _suggest_language(self, clean: str, language: str, analysis: dict[str, Any]) -> dict[str, Any]:
        lang_code = language if language in LANGUAGE_PACKS else "es"
        pack = LANGUAGE_PACKS[lang_code]
        emb = self.language_embs.get(lang_code, np.empty((0, 0), dtype=np.float32))
        hits = self._rank_list(clean, [e["cue"] for e in pack["entries"]], emb, top_k=2)
        best_idx, best_score = hits[0] if hits else (0, 0.5)
        entry = pack["entries"][best_idx]

        replies = [
            {
                "text": r["text"],
                "tone": r["tone"],
                "phonetic": r["phonetic"],
                "meaning": r["meaning"],
                "locale": pack["locale"],
                "source": "language",
                "reason": f"{pack['name']} · {r['tone']}",
                "score": round(min(1.0, max(0.4, best_score)), 3),
            }
            for r in entry["replies"]
        ]

        return {
            "heard": clean,
            "mode": "language",
            "language": lang_code,
            "language_name": pack["name"],
            "locale": pack["locale"],
            "translation_note": entry["meaning"],
            "analysis": analysis,
            "replies": replies,
            "followups": [f"Ask them to repeat gently in {pack['name']}."],
            "engine": "semantic+language-pack" if self.model else "language-pack",
        }

    @staticmethod
    def _build_aac_followups(analysis: dict[str, Any]) -> list[str]:
        intent = analysis.get("intent", "")
        if intent == "Health / Support":
            return ["Could you check again in a little while?", "Thank you for taking care of me."]
        if intent == "Empathy Check":
            return ["Do you want to tell me more?", "I'm glad you told me."]
        if intent == "Choice / Offer":
            return ["Can you give me a minute to decide?", "What do you recommend?"]
        if intent == "Greeting":
            return ["How is your day going?", "It's nice to see you."]
        return ["Could you say that one more time?", "Tell me a bit more."]
