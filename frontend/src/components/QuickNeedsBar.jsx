export default function QuickNeedsBar({ phrases, onSpeakQuick }) {
  if (!phrases?.length) return null;

  return (
    <section className="quick-needs" aria-label="Instant core phrases">
      <span className="quick-label">Quick Needs:</span>
      <div className="quick-list">
        {phrases.map((phrase) => (
          <button
            key={phrase}
            type="button"
            className="quick-btn"
            onClick={() => onSpeakQuick(phrase)}
          >
            {phrase}
          </button>
        ))}
      </div>
    </section>
  );
}
