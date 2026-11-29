/**
 * SMARTFARM 360 - INTELLIGENT MULTILINGUAL AI AGRICULTURAL CHATBOT
 * Supports: English, Tamil (தமிழ்), Hindi (हिन्दी), Telugu (తెలుగు)
 * Features:
 * - Frontend UI translation dictionary for 4 languages (No reliance on Gemini for UI labels)
 * - Automatic language detection & script switching
 * - Speech-to-Text (STT) with locales en-IN, ta-IN, hi-IN, te-IN
 * - Text-to-Speech (TTS) voice playback with native language pronunciation
 * - Contextual multi-turn follow-up question chip rendering
 * - Dedicated government benefit action links & module navigation
 * - Persistent language preference in localStorage
 */

const CHAT_DICTIONARY = {
  en: {
    title: "SmartFarm AI Advisor",
    subtitle: "Powered by Gemini & Verified Agronomy",
    welcome: "Vanakkam & Namaste! I am your <strong>SmartFarm 360 Multilingual Agricultural Advisor</strong>. You can ask me questions by typing or speaking in English, Tamil, Hindi, or Telugu. I also help you apply for PMFBY crop insurance, disaster relief, and KCC loan relief.",
    placeholder: "Ask in English, தமிழ், हिन्दी, తెలుగు...",
    listening: "Listening... Speak your farming question now.",
    analyzing: "AI is analyzing agronomic data & local conditions...",
    micDenied: "Microphone access was denied. You can continue typing your question.",
    micError: "Speech recognition error. Please check your microphone or type.",
    unsupportedSpeech: "Speech recognition is not supported in this browser. Please type your query.",
    readAloud: "🔊 Listen",
    stopAudio: "⏹️ Stop",
    quickOptions: "Select an option:",
    starterBestCrop: "🌾 Best Crop?",
    starterPmfby: "🛡️ PMFBY Insurance",
    starterIrrigation: "💧 Irrigation Need",
    starterKcc: "💳 KCC Relief",
    networkError: "Unable to reach SmartFarm AI server. Please check your connection."
  },
  ta: {
    title: "ஸ்மார்ட்பார்ம் AI ஆலோசகர்",
    subtitle: "ஜெமினி மற்றும் வேளாண் அறிவியல் வழிகாட்டி",
    welcome: "வணக்கம்! நான் உங்கள் <strong>SmartFarm 360 பன்மொழி வேளாண் AI உதவியாளர்</strong>. பயிர் தேர்வு, உரம், பூச்சி மேலாண்மை, நீர் பாசனம், PMFBY பயிர் காப்பீடு மற்றும் அரசு நிவாரணங்கள் பற்றி தமிழில் தட்டச்சு செய்தோ அல்லது பேசியோ கேட்கலாம்.",
    placeholder: "உங்கள் வேளாண் கேள்வியை தமிழில் கேட்கவும்...",
    listening: "கேட்கிறது... உங்கள் கேள்வியை தமிழில் பேசுங்கள்.",
    analyzing: "பயிர் மற்றும் மண் தகவல்களை AI பகுப்பாய்வு செய்கிறது...",
    micDenied: "மைக்ரோஃபோன் அனுமதி மறுக்கப்பட்டது. நீங்கள் தட்டச்சு செய்யலாம்.",
    micError: "குரல் ஏற்பி பிழை. தயவுசெய்து தட்டச்சு செய்து கேட்கவும்.",
    unsupportedSpeech: "உங்கள் உலாவியில் குரல் உள்ளீடு ஆதரிக்கப்படவில்லை. தயவுசெய்து தட்டச்சு செய்யவும்.",
    readAloud: "🔊 கேட்க",
    stopAudio: "⏹️ நிறுத்து",
    quickOptions: "பதிலை தேர்வு செய்யவும்:",
    starterBestCrop: "🌾 சிறந்த பயிர்?",
    starterPmfby: "🛡️ PMFBY காப்பீடு",
    starterIrrigation: "💧 பாசன தேவை",
    starterKcc: "💳 KCC கடன் உதவி",
    networkError: "சர்வரை அணுக முடியவில்லை. இணைய இணைப்பை சரிபார்க்கவும்."
  },
  hi: {
    title: "स्मार्टफार्म AI कृषि सलाहकार",
    subtitle: "जेमिनी और कृषि विज्ञान द्वारा संचालित",
    welcome: "नमस्ते! मैं आपका <strong>SmartFarm 360 बहुभाषी कृषि AI सलाहकार</strong> हूँ। आप फसल चयन, कीट प्रबंधन, खाद, सिंचाई, PMFBY फसल बीमा और सरकारी सहायता योजनाओं के बारे में हिंदी में टाइप करके या बोलकर पूछ सकते हैं।",
    placeholder: "अपनी खेती से संबंधित सवाल हिंदी में पूछें...",
    listening: "सुन रहा हूँ... कृपया अपनी खेती से जुड़ा सवाल बोलें।",
    analyzing: "AI फसल और मौसम की स्थिति का विश्लेषण कर रहा है...",
    micDenied: "माइक्रोफ़ोन की अनुमति अस्वीकृत हुई। आप टाइप कर सकते हैं।",
    micError: "आवाज पहचान में त्रुटि। कृपया टाइप करके पूछें।",
    unsupportedSpeech: "इस ब्राउज़र में स्पीच रिकग्निशन समर्थित नहीं है। कृपया टाइप करें।",
    readAloud: "🔊 सुनें",
    stopAudio: "⏹️ रोकें",
    quickOptions: "एक विकल्प चुनें:",
    starterBestCrop: "🌾 सर्वोत्तम फसल?",
    starterPmfby: "🛡️ PMFBY फसल बीमा",
    starterIrrigation: "💧 सिंचाई की जरूरत",
    starterKcc: "💳 KCC ऋण राहत",
    networkError: "स्मार्टफार्म AI सर्वर से संपर्क नहीं हो सका। कृपया नेटवर्क जांचें।"
  },
  te: {
    title: "స్మార్ట్‌ఫార్మ్ AI వ్యవసాయ సలహాదారు",
    subtitle: "జెమినీ మరియు అధునాతన వ్యవసాయ మార్గదర్శి",
    welcome: "నమస్కారం! నేను మీ <strong>SmartFarm 360 బహుభాషా వ్యవసాయ AI సలహాదారుని</strong>. పంట సిఫార్సు, తెగుళ్ల నివారణ, ఎరువులు, నీటి యాజమాన్యం, PMFBY పంట బీమా మరియు ప్రభుత్వ ఉపశమన పథకాల గురించి తెలుగులో టైప్ చేసి లేదా మాట్లాడి తెలుసుకోవచ్చు.",
    placeholder: "మీ వ్యవసాయ ప్రశ్నను తెలుగులో అడగండి...",
    listening: "వింటున్నాను... దయచేసి మీ వ్యవసాయ ప్రశ్నను మాట్లాడండి.",
    analyzing: "AI పంట మరియు నేల సమాచారాన్ని విశ్లేషిస్తోంది...",
    micDenied: "మైక్రోఫోన్ అనుమతి నిరాకరించబడింది. మీరు టైప్ చేయవచ్చు.",
    micError: "వాయిస్ రికగ్నిషన్ లోపం. దయచేసి టైప్ చేయండి.",
    unsupportedSpeech: "ఈ బ్రౌజర్‌లో వాయిస్ ఇన్‌పుట్ సపోర్ట్ లేదు. దయచేసి టైప్ చేయండి.",
    readAloud: "🔊 వినండి",
    stopAudio: "⏹️ ఆపు",
    quickOptions: "ఒక ఎంపికను ఎంచుకోండి:",
    starterBestCrop: "🌾 అనువైన పంట?",
    starterPmfby: "🛡️ PMFBY బీమా",
    starterIrrigation: "💧 సాగునీటి అవసరం",
    starterKcc: "💳 KCC రుణ సాయం",
    networkError: "AI సర్వర్‌ను సంప్రదించలేకపోయాము. దయచేసి ఇంటర్నెట్ తనిఖీ చేయండి."
  }
};

const LOCALE_MAP = {
  en: "en-IN",
  ta: "ta-IN",
  hi: "hi-IN",
  te: "te-IN"
};

class SmartFarmMultilingualChat {
  constructor() {
    this.currentLang = localStorage.getItem("smartfarm_chat_lang") || "en";
    this.conversationHistory = [];
    this.isRecording = false;
    this.currentUtterance = null;
    this.recognition = null;
    this.synth = window.speechSynthesis;

    this.initDOMElements();
    this.initSpeechRecognition();
    this.applyLanguage(this.currentLang);
    this.bindEvents();
  }

  initDOMElements() {
    this.panel = document.getElementById("chatPanel");
    this.floatBtn = document.getElementById("chatFloatBtn");
    this.closeBtn = document.getElementById("chatCloseBtn");
    this.clearBtn = document.getElementById("chatClearBtn");
    this.langSelect = document.getElementById("chatLangSelect");
    this.messagesContainer = document.getElementById("chatMessages");
    this.welcomeMsg = document.getElementById("chatWelcomeMsg");
    this.input = document.getElementById("chatInput");
    this.sendBtn = document.getElementById("chatSendBtn");
    this.micBtn = document.getElementById("chatMicBtn");
    this.followupContainer = document.getElementById("chatFollowupContainer");
    this.followupChips = document.getElementById("chatFollowupChips");
    this.followupPrompt = document.getElementById("chatFollowupPrompt");
    this.quickChips = document.querySelectorAll(".chat-chip");
    this.unreadBadge = document.getElementById("chatUnreadBadge");
  }

  bindEvents() {
    if (this.floatBtn) {
      this.floatBtn.addEventListener("click", () => this.togglePanel());
    }
    if (this.closeBtn) {
      this.closeBtn.addEventListener("click", () => this.closePanel());
    }
    if (this.clearBtn) {
      this.clearBtn.addEventListener("click", () => this.clearConversation());
    }
    if (this.langSelect) {
      this.langSelect.value = this.currentLang;
      this.langSelect.addEventListener("change", (e) => {
        this.setLanguage(e.target.value);
      });
    }
    if (this.sendBtn) {
      this.sendBtn.addEventListener("click", () => this.sendMessage());
    }
    if (this.input) {
      this.input.addEventListener("keypress", (e) => {
        if (e.key === "Enter") this.sendMessage();
      });
    }
    if (this.micBtn) {
      this.micBtn.addEventListener("click", () => this.toggleSpeechRecognition());
    }

    if (this.quickChips) {
      this.quickChips.forEach(chip => {
        chip.addEventListener("click", () => {
          if (this.input) {
            this.input.value = chip.dataset.query || chip.textContent.trim();
            this.sendMessage();
          }
        });
      });
    }
  }

  togglePanel() {
    if (!this.panel) return;
    const isVisible = this.panel.style.display === "flex";
    if (isVisible) {
      this.closePanel();
    } else {
      this.panel.style.display = "flex";
      if (this.unreadBadge) this.unreadBadge.style.display = "none";
      if (this.input) this.input.focus();
    }
  }

  closePanel() {
    if (this.panel) this.panel.style.display = "none";
    if (this.synth) this.synth.cancel();
    if (this.isRecording) this.stopSpeechRecognition();
  }

  setLanguage(langCode) {
    if (!CHAT_DICTIONARY[langCode]) langCode = "en";
    this.currentLang = langCode;
    localStorage.setItem("smartfarm_chat_lang", langCode);
    if (this.langSelect && this.langSelect.value !== langCode) {
      this.langSelect.value = langCode;
    }
    this.applyLanguage(langCode);
    if (this.recognition) {
      this.recognition.lang = LOCALE_MAP[langCode] || "en-IN";
    }
  }

  applyLanguage(langCode) {
    const dict = CHAT_DICTIONARY[langCode] || CHAT_DICTIONARY.en;
    if (this.input) {
      this.input.placeholder = dict.placeholder;
    }
    if (this.welcomeMsg && this.conversationHistory.length === 0) {
      this.welcomeMsg.innerHTML = dict.welcome;
    }
    if (this.followupPrompt) {
      this.followupPrompt.textContent = dict.quickOptions;
    }
  }

  clearConversation() {
    this.conversationHistory = [];
    if (this.synth) this.synth.cancel();
    if (this.messagesContainer) {
      const dict = CHAT_DICTIONARY[this.currentLang] || CHAT_DICTIONARY.en;
      this.messagesContainer.innerHTML = `
        <div class="chat-msg bot" id="chatWelcomeMsg">
          ${dict.welcome}
        </div>
      `;
    }
    if (this.followupContainer) {
      this.followupContainer.style.display = "none";
      if (this.followupChips) this.followupChips.innerHTML = "";
    }
  }

  initSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      console.warn("Web Speech API not supported in this browser.");
      return;
    }

    this.recognition = new SpeechRecognition();
    this.recognition.lang = LOCALE_MAP[this.currentLang] || "en-IN";
    this.recognition.continuous = false;
    this.recognition.interimResults = true;

    this.recognition.onstart = () => {
      this.isRecording = true;
      if (this.micBtn) {
        this.micBtn.classList.add("mic-recording-pulse");
        this.micBtn.innerHTML = '<i class="fa-solid fa-microphone-lines text-white"></i>';
      }
      const dict = CHAT_DICTIONARY[this.currentLang] || CHAT_DICTIONARY.en;
      if (this.input) {
        this.input.placeholder = dict.listening;
      }
    };

    this.recognition.onresult = (event) => {
      let interim = "";
      for (let i = event.resultIndex; i < event.results.length; ++i) {
        interim += event.results[i][0].transcript;
      }
      if (this.input) {
        this.input.value = interim;
      }
    };

    this.recognition.onerror = (event) => {
      console.error("Speech recognition error:", event.error);
      this.stopSpeechRecognition();
      const dict = CHAT_DICTIONARY[this.currentLang] || CHAT_DICTIONARY.en;
      if (event.error === "not-allowed" || event.error === "permission-denied") {
        this.showToast(dict.micDenied, "warning");
      } else {
        this.showToast(dict.micError, "secondary");
      }
    };

    this.recognition.onend = () => {
      this.stopSpeechRecognition();
      // Auto-send if there is recognized text
      if (this.input && this.input.value.trim().length > 1) {
        this.sendMessage();
      }
    };
  }

  toggleSpeechRecognition() {
    if (!this.recognition) {
      const dict = CHAT_DICTIONARY[this.currentLang] || CHAT_DICTIONARY.en;
      alert(dict.unsupportedSpeech);
      return;
    }
    if (this.isRecording) {
      this.stopSpeechRecognition();
    } else {
      try {
        this.recognition.lang = LOCALE_MAP[this.currentLang] || "en-IN";
        this.recognition.start();
      } catch (err) {
        console.error("Failed to start speech recognition:", err);
      }
    }
  }

  stopSpeechRecognition() {
    this.isRecording = false;
    if (this.micBtn) {
      this.micBtn.classList.remove("mic-recording-pulse");
      this.micBtn.innerHTML = '<i class="fa-solid fa-microphone"></i>';
    }
    const dict = CHAT_DICTIONARY[this.currentLang] || CHAT_DICTIONARY.en;
    if (this.input) {
      this.input.placeholder = dict.placeholder;
    }
    if (this.recognition) {
      try { this.recognition.stop(); } catch (e) {}
    }
  }

  appendMessage(text, sender, meta = {}) {
    if (!this.messagesContainer) return;
    const msgDiv = document.createElement("div");
    msgDiv.className = `chat-msg ${sender}`;

    // Format newlines into paragraphs or line breaks cleanly
    const formattedText = text.replace(/\n\n/g, "<br><br>").replace(/\n/g, "<br>");
    let html = `<div>${formattedText}</div>`;

    if (sender === "bot") {
      const dict = CHAT_DICTIONARY[this.currentLang] || CHAT_DICTIONARY.en;
      html += `
        <div class="d-flex align-items-center justify-content-between mt-2 pt-1 border-top border-light-subtle" style="font-size: 0.72rem; color: #64748B;">
          <span>${meta.source || "SmartFarm AI"} ${meta.detected_language ? `• ${meta.detected_language.toUpperCase()}` : ""}</span>
          <button class="btn btn-sm btn-link p-0 text-success speak-btn text-decoration-none fw-semibold" title="Listen to response">
            ${dict.readAloud}
          </button>
        </div>
      `;
    }

    msgDiv.innerHTML = html;
    this.messagesContainer.appendChild(msgDiv);
    this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;

    // Attach TTS listener to speak button
    if (sender === "bot") {
      const speakBtn = msgDiv.querySelector(".speak-btn");
      if (speakBtn) {
        speakBtn.addEventListener("click", () => this.speakText(text, meta.detected_language || this.currentLang));
      }
    }

    return msgDiv;
  }

  renderFollowupChips(followup) {
    if (!this.followupContainer || !this.followupChips) return;

    if (!followup || !followup.options || followup.options.length === 0) {
      this.followupContainer.style.display = "none";
      this.followupChips.innerHTML = "";
      return;
    }

    const dict = CHAT_DICTIONARY[this.currentLang] || CHAT_DICTIONARY.en;
    if (this.followupPrompt) {
      this.followupPrompt.textContent = dict.quickOptions;
    }

    this.followupChips.innerHTML = "";
    followup.options.forEach(optionText => {
      const chip = document.createElement("button");
      chip.className = "chat-chip-btn";
      chip.textContent = optionText;
      chip.addEventListener("click", () => {
        if (this.input) {
          this.input.value = optionText;
          this.sendMessage();
        }
      });
      this.followupChips.appendChild(chip);
    });

    this.followupContainer.style.display = "block";
    this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
  }

  renderActionButton(action) {
    if (!action || !action.url || !this.messagesContainer) return;

    const actionDiv = document.createElement("div");
    actionDiv.className = "chat-msg bot p-2 bg-light border border-success-subtle rounded-4";
    actionDiv.innerHTML = `
      <div class="d-flex align-items-center justify-content-between gap-2">
        <span class="small fw-semibold text-dark"><i class="fa-solid fa-file-circle-check text-success me-1"></i> ${action.label || action.text || "Application Form"}</span>
        <a href="${action.url}" class="btn btn-sm btn-success rounded-pill px-3 py-1 fw-bold text-nowrap">
          Open Form <i class="fa-solid fa-arrow-up-right-from-square ms-1"></i>
        </a>
      </div>
    `;
    this.messagesContainer.appendChild(actionDiv);
    this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
  }

  speakText(text, lang) {
    if (!this.synth) return;
    this.synth.cancel();

    // Clean markdown/html formatting before speaking
    const cleanText = text.replace(/<[^>]*>/g, "").replace(/[*_#`]/g, "");
    const utterance = new SpeechSynthesisUtterance(cleanText);
    const targetLocale = LOCALE_MAP[lang] || LOCALE_MAP[this.currentLang] || "en-IN";
    utterance.lang = targetLocale;
    utterance.rate = 0.95;

    // Pick best matching voice if available
    const voices = this.synth.getVoices();
    const voice = voices.find(v => v.lang === targetLocale || v.lang.startsWith(targetLocale.split("-")[0]));
    if (voice) {
      utterance.voice = voice;
    }

    this.synth.speak(utterance);
  }

  async sendMessage() {
    const rawText = this.input.value.trim();
    if (!rawText) return;

    const userText = rawText;
    this.appendMessage(userText, "user");
    this.input.value = "";

    // Hide previous follow-up chips while processing
    if (this.followupContainer) {
      this.followupContainer.style.display = "none";
    }

    // Add typing indicator
    const dict = CHAT_DICTIONARY[this.currentLang] || CHAT_DICTIONARY.en;
    const typingDiv = document.createElement("div");
    typingDiv.className = "chat-msg bot typing-indicator";
    typingDiv.innerHTML = `<span class="spinner-border spinner-border-sm text-success me-2" role="status"></span> ${dict.analyzing}`;
    this.messagesContainer.appendChild(typingDiv);
    this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: userText,
          language: this.currentLang,
          conversation_history: this.conversationHistory
        })
      });

      typingDiv.remove();

      if (!response.ok) {
        throw new Error(`Server responded with ${response.status}`);
      }

      const data = await response.json();

      // Update conversation history
      this.conversationHistory.push({ role: "user", text: userText });
      this.conversationHistory.push({ role: "bot", text: data.reply });

      // Automatically switch language selector if detected
      if (data.detected_language && data.detected_language !== this.currentLang) {
        this.setLanguage(data.detected_language);
      }

      // Append bot response
      this.appendMessage(data.reply, "bot", {
        source: data.source,
        detected_language: data.detected_language
      });

      // Render follow-up chips if present
      if (data.followup) {
        this.renderFollowupChips(data.followup);
      }

      // Render action button if present (e.g., direct application link)
      if (data.action) {
        this.renderActionButton(data.action);
      }

      // Auto-speak if the user initiated with voice
      if (this.isRecording) {
        this.speakText(data.reply, data.detected_language || this.currentLang);
      }

    } catch (err) {
      console.error("Chat error:", err);
      typingDiv.remove();
      this.appendMessage(dict.networkError, "bot", { source: "Offline Alert" });
    }
  }

  showToast(message, type = "info") {
    // Graceful in-chat notification
    const noteDiv = document.createElement("div");
    noteDiv.className = `alert alert-${type} py-1 px-3 rounded-pill small my-1 text-center`;
    noteDiv.textContent = message;
    this.messagesContainer.appendChild(noteDiv);
    this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    setTimeout(() => {
      try { noteDiv.remove(); } catch (e) {}
    }, 4000);
  }
}

// Global initialization
document.addEventListener("DOMContentLoaded", () => {
  window.smartFarmMultilingualChat = new SmartFarmMultilingualChat();
});
