const EVERYDAY_TABS = [
  { id: "meeting", label: "Meeting & Interview" },
  { id: "networking", label: "Networking" },
  { id: "language", label: "Language Learner" },
];

export default function Header({
  activeAudience,
  onAudienceChange,
  everydayMode,
  onEverydayModeChange,
  backendStatus,
  highContrast,
  onToggleContrast,
  fontScale,
  onCycleFontScale,
  onOpenDrawer,
}) {
  const ready = backendStatus?.mode === "dataset";

  return (
    <header className="topbar">
      <div className="topbar-inner">
        <div className="brand">
          <div className="brand-mark" aria-hidden="true">RB</div>
          <div>
            <h1>ReplyBridge</h1>
            <p className="brand-sub">Listen. Understand. Respond in one tap.</p>
          </div>
        </div>

        <nav className="audience-switch" aria-label="Application mode">
          <button
            type="button"
            className={`seg-btn ${activeAudience === "aac" ? "active aac" : ""}`}
            onClick={() => onAudienceChange("aac")}
            aria-pressed={activeAudience === "aac"}
          >
            AAC &amp; Assistive
          </button>
          <button
            type="button"
            className={`seg-btn ${activeAudience === "everyday" ? "active everyday" : ""}`}
            onClick={() => onAudienceChange("everyday")}
            aria-pressed={activeAudience === "everyday"}
          >
            Everyday Speaker
          </button>
        </nav>

        <div className="header-actions">
          <span
            className={`status-pill ${backendStatus ? (ready ? "ok" : "warn") : "offline"}`}
            title={
              backendStatus
                ? `${backendStatus.pairs.toLocaleString()} indexed exchanges · ${backendStatus.profile_entries} profile items`
                : "Backend unreachable"
            }
          >
            <span className="status-dot" />
            {backendStatus
              ? ready
                ? `${backendStatus.pairs.toLocaleString()} pairs`
                : "Sample mode"
              : "Offline"}
          </span>

          <button
            type="button"
            className="icon-chip"
            onClick={onCycleFontScale}
            title="Change text size"
            aria-label={`Text size ${fontScale}`}
          >
            A{fontScale === "lg" ? "+" : fontScale === "xl" ? "++" : ""}
          </button>

          <button
            type="button"
            className={`icon-chip ${highContrast ? "active-chip" : ""}`}
            onClick={onToggleContrast}
            title="Toggle high contrast"
            aria-pressed={highContrast}
          >
            Contrast
          </button>

          <button
            type="button"
            className="icon-chip profile-chip"
            onClick={() => onOpenDrawer("profile")}
          >
            Demo Profile
          </button>
        </div>
      </div>

      {activeAudience === "everyday" && (
        <div className="submode-bar">
          <div className="submode-inner" role="tablist" aria-label="Everyday assistant mode">
            {EVERYDAY_TABS.map((tab) => (
              <button
                key={tab.id}
                type="button"
                role="tab"
                aria-selected={everydayMode === tab.id}
                className={`submode-btn ${everydayMode === tab.id ? "active" : ""}`}
                onClick={() => onEverydayModeChange(tab.id)}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>
      )}
    </header>
  );
}
