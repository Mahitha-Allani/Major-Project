export default function ListenerPanel({
  mode,
  heard,
  onHeardChange,
  onSuggest,
  isListening,
  onToggleListen,
  speechSupported,
  examples,
  onPickExample,
  onRandomScenario,
  analysis,
  language,
  languages,
  onLanguageChange,
  loading,
}) {
  const modeLabel =
    mode === "aac"
      ? "What did the other person say?"
      : mode === "meeting"
      ? "What did the interviewer or colleague say?"
      : mode === "networking"
      ? "What did the other person just mention?"
      : "What did they say (or pick a common phrase)?";

  return (
    <section className="card listener-card">
      <div className="card-head">
        <label htmlFor="heard" className="field-label">{modeLabel}</label>
        {mode === "language" && languages?.length > 0 && (
          <select
            className="mini-select"
            value={language}
            onChange={(e) => onLanguageChange(e.target.value)}
            aria-label="Target language"
          >
            {languages.map((lang) => (
              <option key={lang.code} value={lang.code}>
                {lang.name}
              </option>
            ))}
          </select>
        )}
      </div>

      <textarea
        id="heard"
        rows={2}
        value={heard}
        onChange={(e) => onHeardChange(e.target.value)}
        placeholder={
          mode === "aac"
            ? 'e.g., "Do you want coffee or tea?"'
            : mode === "meeting"
            ? 'e.g., "Why is this project behind schedule?"'
            : mode === "networking"
            ? 'e.g., "I just got back from a trip!"'
            : 'e.g., "How are you?"'
        }
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            onSuggest(heard);
          }
        }}
      />

      <div className="action-row">
        {speechSupported && (
          <button
            type="button"
            className={`btn btn-listen ${isListening ? "listening" : ""}`}
            onClick={onToggleListen}
          >
            {isListening ? "Stop Listening" : mode === "aac" ? "Record Partner" : "Listen Live"}
          </button>
        )}

        <button
          type="button"
          className="btn btn-primary"
          onClick={() => onSuggest(heard)}
          disabled={loading}
        >
          {loading ? "Thinking..." : "Suggest Replies"}
        </button>

        {mode === "aac" && (
          <button type="button" className="btn btn-ghost" onClick={onRandomScenario}>
            Random Scenario
          </button>
        )}
      </div>

      {analysis && (
        <div className="analysis-bar" role="status">
          <span className="tag tag-emotion">{analysis.emotion}</span>
          <span className="tag tag-intent">{analysis.intent}</span>
          <span className="analysis-tip">{analysis.tip}</span>
        </div>
      )}

      {examples?.length > 0 && (
        <div className="examples-wrap">
          <span className="examples-label">Try:</span>
          <div className="examples-list">
            {examples.slice(0, 5).map((ex) => (
              <button
                key={ex}
                type="button"
                className="example-chip"
                onClick={() => onPickExample(ex)}
              >
                {ex}
              </button>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
