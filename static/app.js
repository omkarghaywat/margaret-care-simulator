(() => {
  const $ = (selector) => document.querySelector(selector);
  const welcomeView = $("#welcomeView");
  const practiceView = $("#practiceView");
  const startButton = $("#startButton");
  const chatForm = $("#chatForm");
  const messageInput = $("#messageInput");
  const sendButton = $("#sendButton");
  const micButton = $("#micButton");
  const voiceToggle = $("#voiceToggle");
  const voiceToggleLabel = $("#voiceToggleLabel");
  const endButton = $("#endButton");
  const finishPausedButton = $("#finishPausedButton");
  const chatScroll = $("#chatScroll");
  const turnCounter = $("#turnCounter");
  const residentStatus = $("#residentStatus");
  const memoryList = $("#memoryList");
  const composerArea = $("#composerArea");
  const pausedActions = $("#pausedActions");
  const distressBanner = $("#distressBanner");
  const voiceStatusText = $("#voiceStatusText");
  const toast = $("#toast");

  let sessionId = null;
  let studentTurns = 0;
  let voiceReplies = true;
  let recognition = null;
  let isRecording = false;
  let isSending = false;
  let toastTimer = null;
  let voiceAvailable = "speechSynthesis" in window;
  const memories = new Set();

  const memoryLabels = {
    "warmth preference / plan": "Warm room and warm water plan",
    "towel ready plan": "Warm towel ready before deciding",
    "privacy plan": "Privacy and staying covered",
    "step-by-step support": "Explain one step at a time",
    "possible later timing": "A possible later time",
    "music as a comfort option": "Music as a comfort option",
    "a smaller alternative to a shower": "A smaller wash was discussed",
  };

  function showToast(message) {
    toast.textContent = message;
    toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("show"), 2800);
  }

  function setVoiceStatus(message, recording = false) {
    voiceStatusText.textContent = message;
    micButton.classList.toggle("recording", recording);
    micButton.setAttribute("aria-label", recording ? "Stop voice input" : "Start voice input");
    micButton.title = recording ? "Stop listening" : "Speak your message";
  }

  function speakText(text, force = false) {
    if ((!voiceReplies && !force) || !voiceAvailable || !text) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-IN";
    utterance.rate = 0.9;
    utterance.pitch = 0.97;
    const voices = window.speechSynthesis.getVoices();
    const preferred = voices.find((voice) => /^en-IN$/i.test(voice.lang))
      || voices.find((voice) => /^en-GB$/i.test(voice.lang))
      || voices.find((voice) => /^en-US$/i.test(voice.lang));
    if (preferred) utterance.voice = preferred;
    utterance.onerror = () => setVoiceStatus("Voice playback is unavailable. You can keep using text.");
    window.speechSynthesis.speak(utterance);
  }

  function appendMessage(role, content, options = {}) {
    const row = document.createElement("div");
    row.className = `message-row ${role === "user" ? "user" : "assistant"}`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = role === "user" ? "Y" : "M";
    avatar.setAttribute("aria-hidden", "true");

    const contentWrap = document.createElement("div");
    contentWrap.className = "message-content";
    const meta = document.createElement("div");
    meta.className = "message-meta";
    meta.textContent = role === "user" ? "YOU" : options.system ? "PRACTICE NOTE" : "MARGARET";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.textContent = content;
    contentWrap.append(meta, bubble);

    if (role !== "user" && options.speak !== false) {
      const actionWrap = document.createElement("div");
      actionWrap.className = "message-actions";
      const replay = document.createElement("button");
      replay.type = "button";
      replay.className = "speak-again";
      replay.textContent = "↗ Listen again";
      replay.addEventListener("click", () => {
        if (!voiceAvailable) showToast("Voice playback is not supported in this browser.");
        else {
          speakText(content, true);
        }
      });
      actionWrap.append(replay);
      contentWrap.append(actionWrap);
    }

    row.append(avatar, contentWrap);
    chatScroll.append(row);
    chatScroll.scrollTop = chatScroll.scrollHeight;
    if (role !== "user" && options.autoSpeak !== false) speakText(content);
    return row;
  }

  function addTyping() {
    const row = document.createElement("div");
    row.className = "typing-row";
    row.id = "typingRow";
    row.innerHTML = '<span class="typing-dots"><i></i><i></i><i></i></span><span>Margaret is thinking…</span>';
    chatScroll.append(row);
    chatScroll.scrollTop = chatScroll.scrollHeight;
  }

  function removeTyping() {
    $("#typingRow")?.remove();
  }

  function updateVoiceToggle() {
    voiceToggle.classList.toggle("active", voiceReplies);
    voiceToggle.setAttribute("aria-pressed", String(voiceReplies));
    voiceToggleLabel.textContent = voiceReplies ? "Voice replies on" : "Voice replies off";
  }

  function addMemories(items = []) {
    if (!items.length) return;
    items.forEach((item) => memories.add(item));
    memoryList.replaceChildren();
    memories.forEach((item) => {
      const chip = document.createElement("span");
      chip.className = "memory-chip";
      chip.textContent = memoryLabels[item] || item;
      memoryList.append(chip);
    });
  }

  function stopRecognition() {
    if (recognition && isRecording) {
      try { recognition.stop(); } catch (_) { /* already stopped */ }
    }
    isRecording = false;
    micButton.classList.remove("recording");
  }

  function setupSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      micButton.addEventListener("click", () => showToast("Voice input needs Chrome or Edge. You can type your response instead."));
      return;
    }
    recognition = new SpeechRecognition();
    recognition.lang = "en-IN";
    recognition.interimResults = true;
    recognition.continuous = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      isRecording = true;
      setVoiceStatus("Listening… speak naturally, then pause.", true);
    };
    recognition.onresult = (event) => {
      const transcriptParts = [];
      for (let i = 0; i < event.results.length; i += 1) {
        const part = event.results[i][0]?.transcript?.trim();
        if (part) transcriptParts.push(part);
      }
      messageInput.value = transcriptParts.join(" ").replace(/\s+/g, " ").trim();
      autoGrowInput();
      if (event.results[event.results.length - 1].isFinal) {
        setVoiceStatus("Speech captured — review your words, then press Send.");
      }
    };
    recognition.onerror = (event) => {
      const details = event.error === "not-allowed" ? "Microphone access was denied. Allow it in your browser settings." : "I couldn't hear that clearly. Please try again or type instead.";
      setVoiceStatus(details);
      showToast(details);
    };
    recognition.onend = () => {
      isRecording = false;
      micButton.classList.remove("recording");
      if (!messageInput.value.trim()) setVoiceStatus("Microphone ready when you are");
      else if (!voiceStatusText.textContent.startsWith("Speech captured")) setVoiceStatus("Speech captured — review your words, then press Send.");
    };
    micButton.addEventListener("click", () => {
      if (isSending || !sessionId || composerArea.classList.contains("hidden")) return;
      if (isRecording) {
        stopRecognition();
        setVoiceStatus("Listening stopped.");
        return;
      }
      try {
        window.speechSynthesis?.cancel();
        recognition.start();
      } catch (_) {
        showToast("The microphone is already active. Wait a moment and try again.");
      }
    });
  }

  function autoGrowInput() {
    messageInput.style.height = "auto";
    messageInput.style.height = `${Math.min(messageInput.scrollHeight, 100)}px`;
  }

  async function startSession() {
    startButton.disabled = true;
    startButton.innerHTML = "Starting…";
    try {
      const response = await fetch("/api/session/start", { method: "POST" });
      if (!response.ok) throw new Error("Could not start the session.");
      const data = await response.json();
      sessionId = data.session_id;
      $("#composerArea").inert = false; $("#composerArea").style.opacity = ""; $("#pauseButton").textContent = "Pause";
      $("#composerHint").textContent = data.mode === "optional-llm" ? "AI mode is on: what you say is sent to an AI provider. Use made-up names and details only." : "Speak or type. Use made-up names and details only.";
      studentTurns = 0;
      memories.clear();
      memoryList.innerHTML = '<span class="memory-empty">Remembering Margaret’s preferences…</span>';
      addMemories(data.memory_summary || []);
      chatScroll.innerHTML = '<div class="day-divider"><span>BEGINNING OF CONVERSATION</span></div>';
      turnCounter.textContent = "0 student turns";
      residentStatus.textContent = "A little hesitant";
      distressBanner.classList.add("hidden");
      pausedActions.classList.add("hidden");
      composerArea.classList.remove("hidden");
      welcomeView.classList.add("hidden");
      practiceView.classList.remove("hidden");
      appendMessage("assistant", data.greeting);
      messageInput.focus();
      if (!voiceAvailable) setVoiceStatus("Voice playback isn't supported here. Text still works normally.");
    } catch (error) {
      showToast(error.message || "Could not start the session.");
    } finally {
      startButton.disabled = false;
      startButton.innerHTML = 'Start practice <span aria-hidden="true">→</span>';
    }
  }

  async function sendMessage(message) {
    const clean = message.trim();
    if (!clean || !sessionId || isSending) return;
    isSending = true;
    stopRecognition();
    window.speechSynthesis?.cancel();
    studentTurns += 1;
    turnCounter.textContent = `${studentTurns} student turn${studentTurns === 1 ? "" : "s"}`;
    appendMessage("user", clean);
    messageInput.value = "";
    autoGrowInput();
    sendButton.disabled = true;
    messageInput.disabled = true;
    micButton.disabled = true;
    addTyping();
    setVoiceStatus("Margaret is considering what you said…");
    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, message: clean }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Your message could not be sent.");
      removeTyping();
      appendMessage("assistant", data.reply, { system: data.paused || data.system, speak: !(data.paused || data.system), autoSpeak: !(data.paused || data.system) });
      if ((data.paused || data.system) && voiceAvailable && voiceReplies) speakText(data.reply);
      addMemories(data.memory_added);
      if (data.paused) {
        residentStatus.textContent = "Roleplay paused";
        distressBanner.classList.remove("hidden");
        composerArea.classList.add("hidden");
        pausedActions.classList.remove("hidden");
        setVoiceStatus("Roleplay paused. Please speak with your trainer.");
        stopRecognition();
      } else {
        residentStatus.textContent = data.reply.toLowerCase().includes("please don't rush") || data.reply.toLowerCase().includes("give me some space") ? "Feeling pressured" : "Listening";
        setVoiceStatus(voiceReplies ? "Margaret replied. You can continue when ready." : "Voice replies are off. You can continue when ready.");
      }
    } catch (error) {
      removeTyping();
      showToast(error.message || "Something went wrong. Please try again.");
      setVoiceStatus("Message failed to send. Your text is still available to retry.");
      messageInput.value = clean;
      autoGrowInput();
      studentTurns = Math.max(0, studentTurns - 1);
      turnCounter.textContent = `${studentTurns} student turn${studentTurns === 1 ? "" : "s"}`;
    } finally {
      isSending = false;
      sendButton.disabled = false;
      messageInput.disabled = false;
      micButton.disabled = false;
      if (!composerArea.classList.contains("hidden")) messageInput.focus();
    }
  }

  function renderFeedback(feedback) {
    const scores = feedback.scores || {};
    const domainFeedback = $("#domainFeedback");
    domainFeedback.replaceChildren();
    const domainTitles = { communication: "Communication", consent: "Consent", dignity: "Dignity" };
    Object.entries(feedback.domains || {}).forEach(([key, message]) => {
      const card = document.createElement("div");
      card.className = "domain-feedback-card";
      const title = document.createElement("strong");
      title.textContent = domainTitles[key] || key;
      const copy = document.createElement("p");
      copy.textContent = message;
      card.append(title, copy);
      domainFeedback.append(card);
    });
    $("#scoreGrid").style.display = feedback.scores ? "" : "none";
    const scoreItems = [
      ["Overall reflection", scores.overall ?? 0],
      ["Communication", scores.communication ?? 0],
      ["Consent", scores.consent ?? 0],
      ["Dignity", scores.dignity ?? 0],
    ];
    const scoreGrid = $("#scoreGrid");
    scoreGrid.replaceChildren();
    scoreItems.forEach(([label, score]) => {
      const card = document.createElement("div");
      card.className = "score-card";
      const labelEl = document.createElement("span");
      labelEl.textContent = label;
      const value = document.createElement("strong");
      value.textContent = `${score}`;
      const suffix = document.createElement("small");
      suffix.textContent = "/ 100";
      card.append(labelEl, value, suffix);
      scoreGrid.append(card);
    });
    $("#feedbackSummary").textContent = feedback.summary || "Here's what your conversation showed.";
    $("#feedbackNote").textContent = feedback.note || "Use these scores as reflection prompts, not as a clinical measure.";
    fillList($("#strengthList"), feedback.strengths || []);
    fillList($("#improvementList"), feedback.improvements || []);
    $("#feedbackModal").classList.remove("hidden");
  }

  function fillList(element, entries) {
    element.replaceChildren();
    entries.forEach((entry) => {
      const li = document.createElement("li");
      li.textContent = entry;
      element.append(li);
    });
    if (!entries.length) {
      const li = document.createElement("li");
      li.textContent = "No additional observations for this area.";
      element.append(li);
    }
  }

  async function endSession() {
    if (!sessionId) return;
    const oldSession = sessionId;
    stopRecognition();
    window.speechSynthesis?.cancel();
    endButton.disabled = true;
    finishPausedButton.disabled = true;
    try {
      const response = await fetch("/api/session/end", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: oldSession }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Could not end the session.");
      sessionId = null;
      renderFeedback(data.feedback);
    } catch (error) {
      showToast(error.message || "Could not finish the session.");
    } finally {
      endButton.disabled = false;
      finishPausedButton.disabled = false;
    }
  }

  startButton.addEventListener("click", startSession);
  chatForm.addEventListener("submit", (event) => {
    event.preventDefault();
    sendMessage(messageInput.value);
  });
  messageInput.addEventListener("input", autoGrowInput);
  messageInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      chatForm.requestSubmit();
    }
  });
  voiceToggle.addEventListener("click", () => {
    voiceReplies = !voiceReplies;
    if (!voiceReplies) window.speechSynthesis?.cancel();
    updateVoiceToggle();
    setVoiceStatus(voiceReplies ? "Voice replies are on." : "Voice replies are off. Text will still appear.");
  });
  endButton.addEventListener("click", endSession);
  finishPausedButton.addEventListener("click", endSession);
  $("#pauseButton").addEventListener("click", () => {
    const area = $("#composerArea");
    const pausing = !area.inert;
    area.inert = pausing;
    area.style.opacity = pausing ? "0.5" : "";
    $("#pauseButton").textContent = pausing ? "Resume" : "Pause";
    if (!pausing) return;
    window.speechSynthesis?.cancel();
    try { recognition?.abort(); } catch {}
    appendMessage("assistant", "Paused. Press Resume when you are ready, or End session. If something feels hard, talk to your trainer.", { system: true, speak: false, autoSpeak: false });
  });
  $("#closeFeedbackButton").addEventListener("click", () => $("#newSessionButton").click());
  $("#newSessionButton").addEventListener("click", () => {
    $("#feedbackModal").classList.add("hidden");
    practiceView.classList.add("hidden");
    welcomeView.classList.remove("hidden");
    setVoiceStatus("Microphone ready when you are");
  });
  $("#helpButton").addEventListener("click", () => $("#aboutModal").classList.remove("hidden"));
  document.querySelectorAll("[data-close]").forEach((button) => button.addEventListener("click", () => {
    $(`#${button.dataset.close}`).classList.add("hidden");
  }));
  document.querySelectorAll(".modal-backdrop").forEach((backdrop) => backdrop.addEventListener("click", (event) => {
    if (event.target === backdrop && backdrop.id !== "feedbackModal") backdrop.classList.add("hidden");
  }));
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      stopRecognition();
      window.speechSynthesis?.cancel();
    }
  });

  setupSpeechRecognition();
  updateVoiceToggle();
  if (voiceAvailable && window.speechSynthesis.onvoiceschanged !== undefined) {
    window.speechSynthesis.onvoiceschanged = () => {};
  }
})();
