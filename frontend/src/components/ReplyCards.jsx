const SOURCE_LABEL = {
  profile: "Your Profile",
  dataset: "AAC Dataset",
  samples: "Quick Pack",
  pack: "Smart Tip",
  language: "Phrase Tier",
};

export default function ReplyCards({
  mode,
  replies,
  followups,
  translationNote,
  onSelectReply,
  onSpeakOnly,
}) {
  if (!replies?.length) {
    return (
      <section className="empty-state">
        <p>Record what the other person says, type a message, or click a quick example above to see instant reply suggestions.</p>
      </section>
    );
  }

  return (
    <section className="replies-section" aria-live="polite">
      <div className="replies-head">
        <h2>{mode === "aac" ? "Tap a reply to speak it aloud" : "Suggested responses"}</h2>
        {translationNote && <span className="translation-note">{translationNote}</span>}
      </div>

      <div className={`replies-grid ${mode === "aac" ? "aac-grid" : "everyday-grid"}`}>
        {replies.map((item, idx) => (
          <div key={`${item.text}-${idx}`} className={`reply-card source-${item.source}`}>
            <button
              type="button"
              className="reply-main"
              onClick={() => onSelectReply(item)}
            >
              <div className="reply-meta">
                <span className="reply-key">{idx + 1}</span>
                <span className="tag tag-tone">{item.tone}</span>
                <span className={`tag tag-source ${item.source}`}>
                  {SOURCE_LABEL[item.source] || item.source}
                </span>
              </div>
              <div className="reply-text">{item.text}</div>
              {item.phonetic && (
                <div className="reply-phonetic">Say it: {item.phonetic}</div>
              )}
              {item.meaning && (
                <div className="reply-meaning">Meaning: {item.meaning}</div>
              )}
              {item.reason && !item.phonetic && (
                <div className="reply-reason">{item.reason}</div>
              )}
            </button>
            <button
              type="button"
              className="reply-speak-btn"
              onClick={() => onSpeakOnly(item)}
              aria-label={`Speak ${item.text}`}
              title="Speak aloud"
            >
              Speak
            </button>
          </div>
        ))}
      </div>

      {followups?.length > 0 && mode !== "language" && (
        <div className="followups-box">
          <span className="followups-label">Keep it going:</span>
          <div className="followups-list">
            {followups.map((q) => (
              <button
                key={q}
                type="button"
                className="followup-chip"
                onClick={() => onSpeakOnly({ text: q })}
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
