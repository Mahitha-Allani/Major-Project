export const SpeechRecognitionCtor =
  typeof window !== "undefined"
    ? window.SpeechRecognition || window.webkitSpeechRecognition
    : null;

export const speechSupported = Boolean(SpeechRecognitionCtor);
export const ttsSupported = typeof window !== "undefined" && "speechSynthesis" in window;

export function getAvailableVoices() {
  if (!ttsSupported) return [];
  return window.speechSynthesis.getVoices() || [];
}

export function speakText(text, { voiceURI = "", lang = "en-US", rate = 1, pitch = 1, onEnd } = {}) {
  if (!ttsSupported || !text) return;
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.rate = rate;
  utter.pitch = pitch;
  utter.lang = lang;

  const voices = getAvailableVoices();
  if (voiceURI) {
    const chosen = voices.find((v) => v.voiceURI === voiceURI);
    if (chosen) utter.voice = chosen;
  } else if (lang) {
    const prefix = lang.split("-")[0].toLowerCase();
    const match =
      voices.find((v) => v.lang.toLowerCase() === lang.toLowerCase()) ||
      voices.find((v) => v.lang.toLowerCase().startsWith(prefix));
    if (match) utter.voice = match;
  }

  if (onEnd) utter.onend = onEnd;
  window.speechSynthesis.speak(utter);
}

export function stopSpeaking() {
  if (ttsSupported) window.speechSynthesis.cancel();
}

export function friendlySpeechError(code) {
  switch (code) {
    case "not-allowed":
    case "service-not-allowed":
      return "Microphone permission was blocked. Allow mic access in your browser or type below.";
    case "no-speech":
      return "No speech detected yet. Try speaking closer to the mic or tap an example.";
    case "audio-capture":
      return "No microphone found. Check your audio device or type what they said.";
    case "network":
      return "Speech recognition needs an internet connection in this browser. You can type or use sample prompts anytime.";
    default:
      return "Could not capture speech. Try again or type the sentence below.";
  }
}
