/**
 * SMARTFARM 360 - MULTILINGUAL VOICE ASSISTANT (English, Tamil, Hindi, Telugu)
 * Meets all Section 2 & 6 Voice Assistant Requirements:
 * 1. Microphone input in all four languages (en-IN, ta-IN, hi-IN, te-IN).
 * 2. Speech-to-text conversion with real-time transcript streaming.
 * 3. Spoken chatbot audio responses via SpeechSynthesis in matching native voice.
 * 4. Graceful handling of microphone permissions, denial, and unsupported browsers.
 * 5. Instant stop speech button & keyboard text fallback.
 * 6. Multilingual voice navigation across all 8 modules and operational services.
 */

const VOICE_LOCALES = {
  en: "en-IN",
  ta: "ta-IN",
  hi: "hi-IN",
  te: "te-IN"
};

const VOICE_MESSAGES = {
  en: {
    listening: "Listening... Please speak your agricultural query or command.",
    speaking: "Speaking response aloud...",
    idle: "Tap microphone or ask another question.",
    micDenied: "Microphone permission denied. Please allow microphone access in your browser or type below.",
    unsupported: "Speech recognition is not supported in this browser. Please type below.",
    noSpeech: "No speech detected. Tap microphone and try speaking again.",
    error: "Voice error occurred. You can type your request below.",
    processing: "Analyzing spoken request...",
    placeholder: "E.g., recommend crop for red soil, or check pump runtime..."
  },
  ta: {
    listening: "கேட்கிறது... உங்கள் வேளாண் கேள்வி அல்லது வழிகாட்டுதலைப் பேசுங்கள்.",
    speaking: "பதிலை குரல் மூலம் வாசிக்கிறது...",
    idle: "மைக் பட்டனைத் தட்டி மீண்டும் பேசவும்.",
    micDenied: "மைக்ரோஃபோன் அனுமதி மறுக்கப்பட்டது. உலாவியில் மைக் அனுமதியை இயக்கி தட்டச்சு செய்யவும்.",
    unsupported: "உங்கள் உலாவியில் குரல் உள்ளீடு ஆதரிக்கப்படவில்லை. கீழே தட்டச்சு செய்யவும்.",
    noSpeech: "குரல் எதுவும் கண்டறியப்படவில்லை. மீண்டும் முயற்சிக்கவும்.",
    error: "குரல் சேவை பிழை. கீழே தட்டச்சு செய்யலாம்.",
    processing: "உங்கள் குரல் கேள்வியை ஆராய்கிறது...",
    placeholder: "எ.கா. செம்மண்ணுக்கு ஏற்ற பயிர் பரிந்துரை..."
  },
  hi: {
    listening: "सुन रहे हैं... अपना कृषि प्रश्न या कमांड बोलें।",
    speaking: "उत्तर आवाज में सुनाया जा रहा है...",
    idle: "माइक बटन दबाएं और दूसरा सवाल पूछें।",
    micDenied: "माइक्रोफ़ोन की अनुमति अस्वीकृत। कृपया ब्राउज़र में अनुमति दें या नीचे लिखें।",
    unsupported: "आपके ब्राउज़र में वॉइस सुविधा समर्थित नहीं है। कृपया नीचे लिखें।",
    noSpeech: "कोई आवाज नहीं सुनी गई। पुनः प्रयास करें।",
    error: "वॉइस सेवा में त्रुटि। नीचे लिखकर पूछ सकते हैं।",
    processing: "प्रश्न का विश्लेषण किया जा रहा है...",
    placeholder: "उदा. लाल मिट्टी के लिए फसल बताएं या सिंचाई पृष्ठ खोलें..."
  },
  te: {
    listening: "వింటున్నాను... మీ వ్యవసాయ ప్రశ్న లేదా ఆదేశం మాట్లాడండి.",
    speaking: "సమాధానం వినిపిస్తోంది...",
    idle: "మైక్ నొక్కి మరొక ప్రశ్న అడగండి.",
    micDenied: "మైక్రోఫోన్ అనుమతి నిరాకరించబడింది. దయచేసి కింద టైప్ చేయండి.",
    unsupported: "మీ బ్రౌజర్‌లో వాయిస్ ఫీచర్ అందుబాటులో లేదు. దయచేసి కింద టైప్ చేయండి.",
    noSpeech: "మాట గుర్తించబడలేదు. మళ్లీ ప్రయత్నించండి.",
    error: "వాయిస్ సేవలో లోపం. కింద టైప్ చేయవచ్చు.",
    processing: "ప్రశ్నను విశ్లేషిస్తోంది...",
    placeholder: "ఉదా. ఎర్ర నేలకు ఏ పంట మంచిది..."
  }
};

class SmartFarmVoiceAssistant {
  constructor() {
    this.recognition = null;
    this.synth = window.speechSynthesis;
    this.isListening = false;
    this.isSpeaking = false;
    this.voices = [];
    this.currentLang = "en";

    this.initElements();
    this.initSpeechSynthesis();
    this.initSpeechRecognition();
    this.bindEvents();
  }

  initElements() {
    this.floatBtn = document.getElementById("voiceFloatBtn");
    this.dashBtn = document.getElementById("voiceDashBtn");
    this.modal = document.getElementById("voiceModal");
    this.closeBtn = document.getElementById("voiceModalClose");
    this.statusText = document.getElementById("voiceStatusText");
    this.transcriptBox = document.getElementById("voiceTranscript");
    this.fallbackBox = document.getElementById("voiceFallbackInputBox");
    this.fallbackInput = document.getElementById("voiceTextInput");
    this.fallbackSubmit = document.getElementById("voiceTextSubmit");
    this.stopSpeechBtn = document.getElementById("voiceStopSpeechBtn");
    this.retryMicBtn = document.getElementById("voiceRetryMicBtn");
    this.langSelect = document.getElementById("voiceLangSelect");

    if (this.langSelect) {
      this.currentLang = this.langSelect.value || "en";
    }
  }

  initSpeechSynthesis() {
    if (!this.synth) return;
    const loadVoices = () => {
      this.voices = this.synth.getVoices();
    };
    loadVoices();
    if (speechSynthesis.onvoiceschanged !== undefined) {
      speechSynthesis.onvoiceschanged = loadVoices;
    }
  }

  initSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      console.warn("SpeechRecognition not supported in this browser. Enabling text fallback.");
      return;
    }

    this.recognition = new SpeechRecognition();
    this.recognition.lang = VOICE_LOCALES[this.currentLang] || "en-IN";
    this.recognition.continuous = false;
    this.recognition.interimResults = true;

    this.recognition.onstart = () => {
      this.isListening = true;
      const dict = VOICE_MESSAGES[this.currentLang] || VOICE_MESSAGES.en;
      this.updateUIState("listening", dict.listening);
    };

    this.recognition.onresult = (event) => {
      let currentTranscript = "";
      for (let i = event.resultIndex; i < event.results.length; ++i) {
        currentTranscript += event.results[i][0].transcript;
      }
      if (this.transcriptBox) {
        this.transcriptBox.textContent = `"${currentTranscript}"`;
      }
      if (event.results[0].isFinal) {
        this.processTranscript(currentTranscript);
      }
    };

    this.recognition.onerror = (event) => {
      console.error("Speech Recognition Error:", event.error);
      this.isListening = false;
      const dict = VOICE_MESSAGES[this.currentLang] || VOICE_MESSAGES.en;

      if (event.error === "not-allowed" || event.error === "service-not-allowed" || event.error === "permission-denied") {
        this.updateUIState("error", dict.micDenied);
        this.showFallbackInput(true);
      } else if (event.error === "no-speech") {
        this.updateUIState("idle", dict.noSpeech);
      } else {
        this.updateUIState("error", `${dict.error} (${event.error})`);
        this.showFallbackInput(true);
      }
    };

    this.recognition.onend = () => {
      this.isListening = false;
      if (this.floatBtn) this.floatBtn.classList.remove("listening");
    };
  }

  bindEvents() {
    if (this.floatBtn) {
      this.floatBtn.addEventListener("click", () => this.openVoiceModal());
    }
    if (this.dashBtn) {
      this.dashBtn.addEventListener("click", () => this.openVoiceModal());
    }
    if (this.closeBtn) {
      this.closeBtn.addEventListener("click", () => this.closeVoiceModal());
    }
    if (this.stopSpeechBtn) {
      this.stopSpeechBtn.addEventListener("click", () => this.stopSpeaking());
    }
    if (this.retryMicBtn) {
      this.retryMicBtn.addEventListener("click", () => this.startListening());
    }
    if (this.langSelect) {
      this.langSelect.addEventListener("change", (e) => {
        this.setLanguage(e.target.value);
      });
    }
    if (this.fallbackSubmit && this.fallbackInput) {
      this.fallbackSubmit.addEventListener("click", () => {
        const txt = this.fallbackInput.value.trim();
        if (txt) {
          this.processTranscript(txt);
          this.fallbackInput.value = "";
        }
      });
      this.fallbackInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
          this.fallbackSubmit.click();
        }
      });
    }
  }

  setLanguage(lang) {
    if (!VOICE_LOCALES[lang]) return;
    this.currentLang = lang;
    if (this.recognition) {
      this.recognition.lang = VOICE_LOCALES[lang];
    }
    const dict = VOICE_MESSAGES[lang] || VOICE_MESSAGES.en;
    if (this.statusText) {
      this.statusText.textContent = dict.listening;
    }
    if (this.fallbackInput) {
      this.fallbackInput.placeholder = dict.placeholder;
    }
  }

  openVoiceModal() {
    if (this.modal) {
      this.modal.style.display = "flex";
      this.startListening();
    }
  }

  closeVoiceModal() {
    this.stopListening();
    this.stopSpeaking();
    if (this.modal) this.modal.style.display = "none";
  }

  startListening() {
    this.stopSpeaking();
    const dict = VOICE_MESSAGES[this.currentLang] || VOICE_MESSAGES.en;

    if (!this.recognition) {
      this.updateUIState("error", dict.unsupported);
      this.showFallbackInput(true);
      return;
    }

    try {
      this.showFallbackInput(false);
      this.recognition.lang = VOICE_LOCALES[this.currentLang] || "en-IN";
      this.transcriptBox.textContent = dict.listening;
      this.recognition.start();
      if (this.floatBtn) this.floatBtn.classList.add("listening");
    } catch (err) {
      console.warn("Recognition already active or busy:", err);
    }
  }

  stopListening() {
    if (this.recognition && this.isListening) {
      this.recognition.stop();
      this.isListening = false;
    }
    if (this.floatBtn) this.floatBtn.classList.remove("listening");
  }

  stopSpeaking() {
    if (this.synth) {
      this.synth.cancel();
      this.isSpeaking = false;
      if (this.stopSpeechBtn) this.stopSpeechBtn.style.display = "none";
    }
  }

  speak(text, lang = null) {
    if (!this.synth) return;
    this.stopSpeaking();

    const cleanText = text.replace(/<[^>]*>/g, "").replace(/[*_#`]/g, "");
    const utterance = new SpeechSynthesisUtterance(cleanText);
    const targetLocale = VOICE_LOCALES[lang || this.currentLang] || "en-IN";
    utterance.lang = targetLocale;
    utterance.rate = 0.95; // Slightly measured pace for agricultural clarity

    // Select best matching voice for the target locale
    const voices = this.synth.getVoices();
    const voice = voices.find(v => v.lang === targetLocale || v.lang.startsWith(targetLocale.split("-")[0]));
    if (voice) {
      utterance.voice = voice;
    }

    const dict = VOICE_MESSAGES[this.currentLang] || VOICE_MESSAGES.en;

    utterance.onstart = () => {
      this.isSpeaking = true;
      if (this.stopSpeechBtn) this.stopSpeechBtn.style.display = "inline-flex";
      this.updateUIState("speaking", dict.speaking);
    };

    utterance.onend = () => {
      this.isSpeaking = false;
      if (this.stopSpeechBtn) this.stopSpeechBtn.style.display = "none";
      this.updateUIState("idle", dict.idle);
    };

    utterance.onerror = () => {
      this.isSpeaking = false;
      if (this.stopSpeechBtn) this.stopSpeechBtn.style.display = "none";
    };

    this.synth.speak(utterance);
  }

  async processTranscript(text) {
    const dict = VOICE_MESSAGES[this.currentLang] || VOICE_MESSAGES.en;
    this.updateUIState("processing", dict.processing);

    try {
      const response = await fetch("/api/voice/intent", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ 
          transcript: text,
          language: this.currentLang
        })
      });

      const data = await response.json();
      const respLang = data.language || this.currentLang;

      if (data.type === "navigation") {
        this.transcriptBox.textContent = `${data.speech_text}`;
        this.speak(data.speech_text, respLang);
        setTimeout(() => {
          window.location.href = data.redirect_url;
        }, 1300);
      } else if (data.type === "speak" || data.type === "speech_answer") {
        this.transcriptBox.textContent = data.speech_text;
        this.speak(data.speech_text, respLang);
      }
    } catch (err) {
      console.error("Voice process error:", err);
      this.updateUIState("error", "Could not process command. Please check network connection.");
    }
  }

  updateUIState(state, message) {
    if (this.statusText) this.statusText.textContent = message;
  }

  showFallbackInput(show) {
    if (this.fallbackBox) {
      this.fallbackBox.style.display = show ? "block" : "none";
    }
  }
}

document.addEventListener("DOMContentLoaded", () => {
  window.smartFarmVoice = new SmartFarmVoiceAssistant();
});
