import { useCallback, useEffect, useRef, useState } from "react";
import Header from "./components/Header.jsx";
import QuickNeedsBar from "./components/QuickNeedsBar.jsx";
import ListenerPanel from "./components/ListenerPanel.jsx";
import ReplyCards from "./components/ReplyCards.jsx";
import {
  fetchProfile,
  fetchRandomScenario,
  fetchScenarios,
  fetchStatus,
  fetchSuggestions,
  sendFeedback,
} from "./utils/api.js";
import {
  friendlySpeechError,
  speakText,
  SpeechRecognitionCtor,
  speechSupported,
} from "./utils/speech.js";

const DEFAULT_QUICK_NEEDS = [
  "Yes, please.",
  "No, thank you.",
  "Please wait a moment.",
  "Could you repeat that?",
  "I need help, please.",
  "Thank you!",
];

export default function App() {
  const [activeAudience, setActiveAudience] = useState("aac"); // "aac" | "everyday"
  const [everydayMode, setEverydayMode] = useState("meeting"); // "meeting" | "networking" | "language"
  const mode = activeAudience === "aac" ? "aac" : everydayMode;

  const [language, setLanguage] = useState("es");
  const [heard, setHeard] = useState("");
  const [replies, setReplies] = useState([]);
  const [followups, setFollowups] = useState([]);
  const [analysis, setAnalysis] = useState(null);
  const [translationNote, setTranslationNote] = useState("");
  const [statusMsg, setStatusMsg] = useState("Loading...");
  const [loading, setLoading] = useState(false);

  const [backendStatus, setBackendStatus] = useState(null);
  const [scenarios, setScenarios] = useState({});
  const [profile, setProfile] = useState(null);
  const [showProfileCard, setShowProfileCard] = useState(false);

  const [highContrast, setHighContrast] = useState(false);
  const [fontScale, setFontScale] = useState("md"); // "md" | "lg" | "xl"
  const [isListening, setIsListening] = useState(false);
  const [history, setHistory] = useState([]);

  const recRef = useRef(null);

  useEffect(() => {
    Promise.all([
      fetchStatus().catch(() => null),
      fetchScenarios().catch(() => ({})),
      fetchProfile().catch(() => null),
    ]).then(([st, sc, pf]) => {
      setBackendStatus(st);
      setScenarios(sc || {});
      setProfile(pf);
      if (!st) {
        setStatusMsg("Start the backend server, then reload this page.");
      } else if (st.mode === "dataset") {
        setStatusMsg(`Ready with ${st.pairs.toLocaleString()} real AAC exchanges and your personal profile.`);
      } else {
        setStatusMsg("Running with built-in demo phrases.");
      }
    });
  }, []);

  const runSuggest = useCallback(
    async (text, overrideMode = mode, overrideLang = language) => {
      const clean = (text || "").trim();
      if (!clean) {
        setStatusMsg("Type, pick an example, or record what the other person said.");
        return;
      }
      setLoading(true);
      setStatusMsg("Finding the best replies...");
      try {
        const data = await fetchSuggestions({
          text: clean,
          mode: overrideMode,
          tone: "all",
          language: overrideLang,
          history,
          count: overrideMode === "aac" ? 5 : 4,
        });
        setReplies(data.replies || []);
        setFollowups(data.followups || []);
        setAnalysis(data.analysis || null);
        setTranslationNote(data.translation_note || "");
        setHistory((prev) => [...prev.slice(-5), { speaker: "partner", text: clean }]);
        setStatusMsg(
          overrideMode === "aac"
            ? "Tap any reply (or press 1–5) to speak it aloud."
            : "Click any suggestion to hear or use it."
        );
      } catch {
        setStatusMsg("Could not fetch replies. Make sure the backend is running.");
      } finally {
        setLoading(false);
      }
    },
    [mode, language, history]
  );

  // Number keys 1–5 quick-speak replies in AAC mode
  useEffect(() => {
    function onKey(e) {
      if (["INPUT", "TEXTAREA", "SELECT"].includes(e.target.tagName)) return;
      const n = Number(e.key);
      if (n >= 1 && n <= replies.length) {
        const chosen = replies[n - 1];
        if (chosen) handleSelectReply(chosen);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  function stopListening() {
    if (recRef.current) {
      try {
        recRef.current.stop();
      } catch {
        // ignore stop errors
      }
      recRef.current = null;
    }
    setIsListening(false);
  }

  function handleToggleListen() {
    if (!speechSupported) return;
    if (isListening) {
      stopListening();
      setStatusMsg("Stopped listening.");
      return;
    }
    const rec = new SpeechRecognitionCtor();
    rec.lang = "en-IN";
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    rec.onresult = (e) => {
      const text = e.results?.[0]?.[0]?.transcript || "";
      if (text) {
        setHeard(text);
        runSuggest(text);
      }
    };
    rec.onerror = (e) => {
      setStatusMsg(friendlySpeechError(e.error));
      setIsListening(false);
    };
    rec.onend = () => {
      setIsListening(false);
      recRef.current = null;
    };
    recRef.current = rec;
    try {
      rec.start();
      setIsListening(true);
      setStatusMsg("Listening to the other person...");
    } catch {
      setIsListening(false);
      setStatusMsg("Could not start microphone. Try typing instead.");
    }
  }

  function handleSelectReply(item) {
    speakText(item.text, { lang: item.locale || "en-US" });
    setHistory((prev) => [...prev.slice(-5), { speaker: "user", text: item.text }]);
    setStatusMsg(`Spoke: "${item.text}"`);
    sendFeedback(item.text);
  }

  function handleSpeakOnly(item) {
    speakText(item.text, { lang: item.locale || "en-US" });
    setStatusMsg(`Spoke: "${item.text}"`);
  }

  function handleQuickSpeak(phrase) {
    speakText(phrase, { lang: "en-US" });
    setHistory((prev) => [...prev.slice(-5), { speaker: "user", text: phrase }]);
    setStatusMsg(`Spoke: "${phrase}"`);
  }

  async function handleRandomScenario() {
    try {
      const row = await fetchRandomScenario();
      setHeard(row.partner);
      runSuggest(row.partner, "aac");
    } catch {
      setStatusMsg("Could not load a random scenario.");
    }
  }

  function handleAudienceChange(next) {
    stopListening();
    setActiveAudience(next);
    const nextMode = next === "aac" ? "aac" : everydayMode;
    setReplies([]);
    setFollowups([]);
    setAnalysis(null);
    setTranslationNote("");
    if (heard.trim()) runSuggest(heard, nextMode);
  }

  function handleEverydayModeChange(next) {
    stopListening();
    setEverydayMode(next);
    setReplies([]);
    setFollowups([]);
    setAnalysis(null);
    setTranslationNote("");
    if (heard.trim()) runSuggest(heard, next, language);
  }

  function handleLanguageChange(nextLang) {
    setLanguage(nextLang);
    if (heard.trim()) runSuggest(heard, "language", nextLang);
  }

  function cycleFontScale() {
    setFontScale((prev) => (prev === "md" ? "lg" : prev === "lg" ? "xl" : "md"));
  }

  const quickNeeds = profile?.quick_needs?.length ? profile.quick_needs : DEFAULT_QUICK_NEEDS;

  return (
    <div className={`app-shell mode-${mode} font-${fontScale} ${highContrast ? "high-contrast" : ""}`}>
      <Header
        activeAudience={activeAudience}
        onAudienceChange={handleAudienceChange}
        everydayMode={everydayMode}
        onEverydayModeChange={handleEverydayModeChange}
        backendStatus={backendStatus}
        highContrast={highContrast}
        onToggleContrast={() => setHighContrast((v) => !v)}
        fontScale={fontScale}
        onCycleFontScale={cycleFontScale}
        onOpenDrawer={() => setShowProfileCard((v) => !v)}
      />

      <main className="main-container">
        {activeAudience === "aac" && (
          <QuickNeedsBar phrases={quickNeeds} onSpeakQuick={handleQuickSpeak} />
        )}

        {showProfileCard && (
          <section className="card profile-preview">
            <div className="card-head">
              <h2>Demo Profile Snapshot (Personal RAG)</h2>
              <button type="button" className="btn btn-ghost" onClick={() => setShowProfileCard(false)}>
                Close
              </button>
            </div>
            <div className="profile-grid">
              <div><strong>Name:</strong> {profile?.name || "Alex"}</div>
              <div><strong>Drinks:</strong> {profile?.drink_preferences || "Warm ginger tea or water"}</div>
              <div><strong>Routine:</strong> {profile?.daily_routine || "Medicine at 8:30 AM & 9:00 PM"}</div>
              <div><strong>Caregiver:</strong> {profile?.emergency_contact || "Sister Priya"}</div>
            </div>
            <p className="profile-note">
              Ask things like <em>&ldquo;When is your medicine?&rdquo;</em> or <em>&ldquo;Do you want coffee or tea?&rdquo;</em> in AAC mode to see personalized answers appear automatically.
            </p>
          </section>
        )}

        <ListenerPanel
          mode={mode}
          heard={heard}
          onHeardChange={setHeard}
          onSuggest={(t) => runSuggest(t)}
          isListening={isListening}
          onToggleListen={handleToggleListen}
          speechSupported={speechSupported}
          examples={scenarios[mode] || []}
          onPickExample={(ex) => {
            setHeard(ex);
            runSuggest(ex);
          }}
          onRandomScenario={handleRandomScenario}
          analysis={analysis}
          language={language}
          languages={backendStatus?.languages || []}
          onLanguageChange={handleLanguageChange}
          loading={loading}
        />

        <ReplyCards
          mode={mode}
          replies={replies}
          followups={followups}
          translationNote={translationNote}
          onSelectReply={handleSelectReply}
          onSpeakOnly={handleSpeakOnly}
        />

        {history.length > 0 && (
          <section className="card history-card">
            <div className="card-head">
              <h3>Recent conversation</h3>
              <button type="button" className="btn btn-ghost" onClick={() => setHistory([])}>
                Clear
              </button>
            </div>
            <ul className="history-list">
              {history.map((turn, idx) => (
                <li key={idx} className={`turn turn-${turn.speaker}`}>
                  <span className="turn-role">{turn.speaker === "partner" ? "Partner" : "You"}</span>
                  <span>{turn.text}</span>
                </li>
              ))}
            </ul>
          </section>
        )}

        <p className="status-footer" role="status">{statusMsg}</p>
      </main>
    </div>
  );
}
