const JSON_HEADERS = { "Content-Type": "application/json" };

async function request(path, options = {}) {
  const res = await fetch(path, options);
  if (!res.ok) {
    const detail = await res.text().catch(() => "");
    throw new Error(`HTTP ${res.status}${detail ? `: ${detail}` : ""}`);
  }
  return res.json();
}

export function fetchStatus() {
  return request("/api/status");
}

export function fetchScenarios() {
  return request("/api/scenarios");
}

export function fetchRandomScenario() {
  return request("/api/conversations/random");
}

export function fetchProfile() {
  return request("/api/profile");
}

export function saveProfile(profile) {
  return request("/api/profile", {
    method: "PUT",
    headers: JSON_HEADERS,
    body: JSON.stringify(profile),
  });
}

export function fetchSuggestions({ text, mode, tone, language, history, count = 5 }) {
  return request("/api/suggest", {
    method: "POST",
    headers: JSON_HEADERS,
    body: JSON.stringify({
      text: text.trim(),
      mode,
      tone,
      language,
      history: (history || []).slice(-6).map((t) => ({
        speaker: t.speaker,
        text: t.text,
      })),
      count,
    }),
  });
}

export function sendFeedback(reply) {
  return request("/api/feedback", {
    method: "POST",
    headers: JSON_HEADERS,
    body: JSON.stringify({ reply }),
  }).catch(() => null);
}
