/* Voice-Only Mock Interview Engine (SpeechSynthesis + Web Speech API) */

document.addEventListener("DOMContentLoaded", () => {
    const appEl = document.getElementById("interviewApp");
    if (!appEl) return;

    const EMPTY_PLACEHOLDER =
        "Click \"Start Speaking\" and answer aloud using your microphone. Your recognized speech will appear here for review.";

    const state = {
        sessionId: Number(appEl.dataset.sessionId),
        questionId: appEl.dataset.questionId,
        questionNumber: Number(appEl.dataset.questionNumber),
        totalQuestions: Number(appEl.dataset.totalQuestions),
        csrfToken: appEl.dataset.csrfToken,
        questionUrl: appEl.dataset.questionUrl,
        answerUrl: appEl.dataset.answerUrl,
        ttsUrl: appEl.dataset.ttsUrl || "/tts",
        ttsVoiceId: appEl.dataset.ttsVoice || "en-IN-NeerjaExpressiveNeural",
        isCompleted: false,
        resultUrl: "",
        isListening: false,
        isStartingMic: false,
        manualStopRequested: false,
        hasAudioStarted: false,
        hasSpeechStarted: false,
        gotTranscriptResult: false,
        lastRecognitionError: "",
        micStartTimer: null,
        noVoiceTimer: null,
        recognition: null,
        fixedVoice: null,
        fixedVoiceId: null,
        submittedCurrent: false,
        isSubmitting: false,
        isLoadingNext: false,
        transcript: "",
    };

    // DOM references
    const questionBadge = document.getElementById("questionBadge");
    const questionTextEl = document.getElementById("questionText");
    const questionCounterEl = document.getElementById("questionCounter");
    const progressPercentEl = document.getElementById("progressPercent");
    const progressBarEl = document.getElementById("progressBar");

    const replayQuestionBtn = document.getElementById("replayQuestionBtn");
    const stopTtsBtn = document.getElementById("stopTtsBtn");

    const micIndicator = document.getElementById("micIndicator");
    const micStatusText = document.getElementById("micStatusText");
    const soundBars = document.getElementById("soundBars");
    const startSpeakingBtn = document.getElementById("startSpeakingBtn");
    const stopSpeakingBtn = document.getElementById("stopSpeakingBtn");
    const retryAnswerBtn = document.getElementById("retryAnswerBtn");

    const interimBox = document.getElementById("interimBox");
    const interimText = document.getElementById("interimText");
    const transcriptDisplayEl = document.getElementById("answerTranscriptDisplay");
    const wordCounterEl = document.getElementById("wordCounter");
    const submitAnswerBtn = document.getElementById("submitAnswerBtn");
    const alertBox = document.getElementById("interviewAlert");

    const feedbackPanel = document.getElementById("feedbackPanel");
    const evalSummaryEl = document.getElementById("evalSummary");
    const evalOverallScoreEl = document.getElementById("evalOverallScore");
    const scoreRelevanceEl = document.getElementById("scoreRelevance");
    const scoreCoverageEl = document.getElementById("scoreCoverage");
    const scoreStructureEl = document.getElementById("scoreStructure");
    const scoreClarityEl = document.getElementById("scoreClarity");
    const barRelevanceEl = document.getElementById("barRelevance");
    const barCoverageEl = document.getElementById("barCoverage");
    const barStructureEl = document.getElementById("barStructure");
    const barClarityEl = document.getElementById("barClarity");
    const positivePointsList = document.getElementById("positivePointsList");
    const improvementsList = document.getElementById("improvementsList");
    const evalSuggestionEl = document.getElementById("evalSuggestion");
    const sampleAnswerBox = document.getElementById("sampleAnswerBox");
    const evalSampleAnswerEl = document.getElementById("evalSampleAnswer");
    const nextQuestionBtn = document.getElementById("nextQuestionBtn");

    // -----------------------------------------------------------------------
    // Helpers & Transcript Rendering
    // -----------------------------------------------------------------------
    function showAlert(message, type = "info") {
        if (!message) {
            alertBox.hidden = true;
            alertBox.textContent = "";
            alertBox.className = "inline-alert";
            return;
        }
        alertBox.textContent = message;
        alertBox.className = `inline-alert is-${type}`;
        alertBox.hidden = false;
    }

    function renderTranscript() {
        const text = state.transcript.trim();
        if (text) {
            transcriptDisplayEl.textContent = text;
            transcriptDisplayEl.classList.remove("is-empty");
        } else {
            transcriptDisplayEl.textContent = EMPTY_PLACEHOLDER;
            transcriptDisplayEl.classList.add("is-empty");
        }
        const count = text ? text.split(/\s+/).length : 0;
        wordCounterEl.textContent = `${count} word${count === 1 ? "" : "s"}`;
    }

    function setMicUI(mode, statusMessage) {
        micIndicator.classList.remove("listening", "speaking-tts");
        soundBars.classList.remove("active");

        if (mode === "listening") {
            micIndicator.classList.add("listening");
            soundBars.classList.add("active");
            startSpeakingBtn.disabled = true;
            stopSpeakingBtn.disabled = false;
        } else if (mode === "tts") {
            micIndicator.classList.add("speaking-tts");
            soundBars.classList.add("active");
        } else {
            startSpeakingBtn.disabled = !state.recognition || state.submittedCurrent;
            stopSpeakingBtn.disabled = true;
        }
        micStatusText.textContent = statusMessage;
    }

    function updateProgressUI(currentNum, totalNum, completedCount) {
        const pct = Math.round((completedCount / Math.max(totalNum, 1)) * 100);
        questionCounterEl.textContent = `Question ${currentNum} of ${totalNum}`;
        progressPercentEl.textContent = `${pct}%`;
        progressBarEl.style.width = `${pct}%`;
    }

    // -----------------------------------------------------------------------
    // Text-to-Speech (Genuine Indian English Female Voice: en-IN-NeerjaExpressiveNeural)
    // -----------------------------------------------------------------------
    const browserTtsSupported = "speechSynthesis" in window && "SpeechSynthesisUtterance" in window;
    const FIXED_VOICE_LANG = "en-IN";
    const INDIAN_FEMALE_VOICE_PRIORITY = [
        "neerja online (natural)",
        "neerja",
        "kavya",
        "ananya",
        "heera",
        "veena",
        "isha",
        "sangeeta",
        "priya",
        "aditi",
        "raveena",
        "female",
        "natural",
        "google",
    ];
    const INDIAN_VOICE_UNAVAILABLE_MSG =
        "The Indian English (en-IN) interviewer voice could not be reached (check your internet connection for neural audio). Playback is paused rather than switching to a foreign accent—please read the question above and answer using your microphone.";

    let ttsPlaybackId = 0;
    let ttsPauseTimer = null;
    let activeUtterance = null;
    let activeAudio = null;
    let ttsFetchController = null;
    const audioBlobCache = new Map();
    const SENTENCE_PAUSE_MS = 320;
    const SpeechRecognitionClass = window.SpeechRecognition || window.webkitSpeechRecognition;

    function getVoiceIdentifier(voice) {
        return voice ? (voice.voiceURI || voice.name || "") : "";
    }

    function isIndianEnglishVoice(voice) {
        if (!voice) return false;
        const lang = (voice.lang || "").toLowerCase().replace(/_/g, "-");
        const name = (voice.name || "").toLowerCase();
        return lang === "en-in" || lang.startsWith("en-in-") || (lang.startsWith("en") && name.includes("india"));
    }

    function notifyIndianVoiceUnavailable() {
        stopTtsBtn.hidden = true;
        if (!state.isListening && SpeechRecognitionClass) {
            setMicUI("idle", "Ready to listen (Indian English audio unavailable)");
            showAlert(INDIAN_VOICE_UNAVAILABLE_MSG, "warn");
        }
    }

    function resolveFixedVoice() {
        if (!browserTtsSupported) {
            return { voice: null, voicesLoaded: true };
        }

        const allVoices = window.speechSynthesis.getVoices();
        if (!allVoices.length) {
            return { voice: state.fixedVoice, voicesLoaded: false };
        }

        const indianVoices = [...allVoices]
            .filter(isIndianEnglishVoice)
            .sort((a, b) => getVoiceIdentifier(a).localeCompare(getVoiceIdentifier(b)));

        if (!indianVoices.length) {
            state.fixedVoice = null;
            state.fixedVoiceId = null;
            return { voice: null, voicesLoaded: true };
        }

        if (state.fixedVoiceId) {
            const locked = indianVoices.find((v) => getVoiceIdentifier(v) === state.fixedVoiceId);
            if (locked) {
                state.fixedVoice = locked;
                return { voice: locked, voicesLoaded: true };
            }
        }

        let chosen = null;
        for (const pattern of INDIAN_FEMALE_VOICE_PRIORITY) {
            chosen = indianVoices.find((v) => v.name && v.name.toLowerCase().includes(pattern));
            if (chosen) break;
        }

        state.fixedVoice = chosen || indianVoices[0];
        state.fixedVoiceId = getVoiceIdentifier(state.fixedVoice);
        return { voice: state.fixedVoice, voicesLoaded: true };
    }

    function formatTextForClearSpeech(text) {
        return String(text || "")
            .replace(/\bCOGNIFY\b/g, "Cognify")
            .replace(/\*\*kwargs/g, "double star kwargs")
            .replace(/\*args/g, "star args")
            .replace(/O\(n\^2\)/gi, "O of n squared")
            .replace(/O\(log n\)/gi, "O of log n")
            .replace(/O\(1\)/gi, "O of 1")
            .replace(/O\(n\)/gi, "O of n")
            .replace(/\(==\)/g, "double equals")
            .replace(/CI\/CD/g, "C I C D")
            .replace(/A\/B test/g, "A B test")
            .replace(/\bROW_NUMBER\b/g, "row number")
            .replace(/\bDENSE_RANK\b/g, "dense rank")
            .replace(/\s*—\s*/g, ", ")
            .replace(/\s+/g, " ")
            .trim();
    }

    function splitIntoSentences(text) {
        const matches = String(text || "").match(/[^.!?]+(?:[.!?]+|$)/g);
        if (!matches) return text ? [text] : [];
        return matches.map((s) => s.trim()).filter(Boolean);
    }

    function resetMicAfterSpeech() {
        stopTtsBtn.hidden = true;
        if (!state.isListening) {
            setMicUI("idle", state.recognition ? "Ready to listen" : "Speech recognition unavailable in this browser");
        }
    }

    function stopTTS() {
        ttsPlaybackId += 1;
        if (ttsFetchController) {
            ttsFetchController.abort();
            ttsFetchController = null;
        }
        if (ttsPauseTimer !== null) {
            window.clearTimeout(ttsPauseTimer);
            ttsPauseTimer = null;
        }
        if (activeAudio) {
            activeAudio.pause();
            activeAudio.currentTime = 0;
            activeAudio = null;
        }
        activeUtterance = null;
        if (browserTtsSupported) {
            window.speechSynthesis.cancel();
        }
        resetMicAfterSpeech();
    }

    function speakWithLocalIndianVoice(text, playbackId) {
        if (!browserTtsSupported || !text) {
            notifyIndianVoiceUnavailable();
            return;
        }

        const voiceResult = resolveFixedVoice();
        if (!voiceResult.voice) {
            // Never fall back silently to a non-Indian voice
            notifyIndianVoiceUnavailable();
            return;
        }

        const sentences = splitIntoSentences(formatTextForClearSpeech(text));
        if (!sentences.length) return;
        const lockedIndianVoice = voiceResult.voice;

        function speakSentenceAt(index) {
            if (playbackId !== ttsPlaybackId || index >= sentences.length) {
                return;
            }

            const utterance = new SpeechSynthesisUtterance(sentences[index]);
            activeUtterance = utterance;
            utterance.voice = lockedIndianVoice;
            utterance.lang = FIXED_VOICE_LANG;
            utterance.rate = 0.88;
            utterance.pitch = 1.0;
            utterance.volume = 1.0;

            utterance.onstart = () => {
                if (playbackId !== ttsPlaybackId) return;
                stopTtsBtn.hidden = false;
                if (!state.isListening) {
                    setMicUI("tts", "Reading question aloud...");
                }
            };

            utterance.onend = () => {
                if (playbackId !== ttsPlaybackId) return;
                if (index + 1 < sentences.length) {
                    ttsPauseTimer = window.setTimeout(() => {
                        ttsPauseTimer = null;
                        speakSentenceAt(index + 1);
                    }, SENTENCE_PAUSE_MS);
                    return;
                }
                activeUtterance = null;
                resetMicAfterSpeech();
            };

            utterance.onerror = () => {
                if (playbackId !== ttsPlaybackId) return;
                activeUtterance = null;
                resetMicAfterSpeech();
            };

            window.speechSynthesis.speak(utterance);
        }

        speakSentenceAt(0);
    }

    async function playAudioUrl(audioUrl, text, playbackId) {
        if (playbackId !== ttsPlaybackId) return;

        const audio = new Audio(audioUrl);
        audio.volume = 1.0;
        activeAudio = audio;

        audio.onended = () => {
            if (playbackId !== ttsPlaybackId) return;
            activeAudio = null;
            resetMicAfterSpeech();
        };

        audio.onerror = () => {
            if (playbackId !== ttsPlaybackId) return;
            activeAudio = null;
            speakWithLocalIndianVoice(text, playbackId);
        };

        stopTtsBtn.hidden = false;
        if (!state.isListening) {
            setMicUI("tts", "Reading question aloud...");
        }

        try {
            await audio.play();
        } catch (err) {
            if (playbackId !== ttsPlaybackId) return;
            activeAudio = null;
            stopTtsBtn.hidden = true;
            if (err && err.name === "NotAllowedError") {
                if (!state.isListening && state.recognition) {
                    setMicUI("idle", "Ready — click Replay Question to hear audio");
                }
                return;
            }
            speakWithLocalIndianVoice(text, playbackId);
        }
    }

    async function speakQuestion(text) {
        if (!text) return;

        if (state.isListening || state.isStartingMic) {
            stopActiveRecognition(true);
            state.isListening = false;
        }

        stopTTS();
        const playbackId = ttsPlaybackId;
        const cacheKey = `${state.ttsVoiceId}:${state.questionId}`;

        if (audioBlobCache.has(cacheKey)) {
            await playAudioUrl(audioBlobCache.get(cacheKey), text, playbackId);
            return;
        }

        stopTtsBtn.hidden = false;
        if (!state.isListening) {
            setMicUI("tts", "Preparing Indian English voice...");
        }

        ttsFetchController = new AbortController();
        try {
            const response = await fetch(state.ttsUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRF-Token": state.csrfToken,
                    "X-Requested-With": "XMLHttpRequest",
                },
                body: JSON.stringify({
                    session_id: state.sessionId,
                    question_id: state.questionId,
                }),
                signal: ttsFetchController.signal,
            });

            if (playbackId !== ttsPlaybackId) return;

            if (!response.ok || !(response.headers.get("Content-Type") || "").includes("audio")) {
                speakWithLocalIndianVoice(text, playbackId);
                return;
            }

            const blob = await response.blob();
            if (playbackId !== ttsPlaybackId) return;

            const audioUrl = URL.createObjectURL(blob);
            audioBlobCache.set(cacheKey, audioUrl);
            ttsFetchController = null;
            await playAudioUrl(audioUrl, text, playbackId);
        } catch (err) {
            if (err && err.name === "AbortError") return;
            if (playbackId !== ttsPlaybackId) return;
            ttsFetchController = null;
            speakWithLocalIndianVoice(text, playbackId);
        }
    }

    if (browserTtsSupported) {
        resolveFixedVoice();
        if (typeof window.speechSynthesis.onvoiceschanged !== "undefined") {
            window.speechSynthesis.onvoiceschanged = resolveFixedVoice;
        }
    }

    replayQuestionBtn.addEventListener("click", () => {
        speakQuestion(questionTextEl.textContent.trim());
    });
    stopTtsBtn.addEventListener("click", stopTTS);

    setTimeout(() => {
        speakQuestion(questionTextEl.textContent.trim());
    }, 300);

    // -----------------------------------------------------------------------
    // Speech-to-Text (Web Speech API Only)
    // -----------------------------------------------------------------------

    function clearMicTimers() {
        if (state.micStartTimer !== null) {
            window.clearTimeout(state.micStartTimer);
            state.micStartTimer = null;
        }
        if (state.noVoiceTimer !== null) {
            window.clearTimeout(state.noVoiceTimer);
            state.noVoiceTimer = null;
        }
    }

    function stopActiveRecognition(abortNow = false) {
        clearMicTimers();
        state.isStartingMic = false;
        const activeRec = state.recognition;
        if (!activeRec) return;
        state.manualStopRequested = true;
        try {
            if (abortNow && typeof activeRec.abort === "function") {
                activeRec.abort();
            } else {
                activeRec.stop();
            }
        } catch (_) {
            // Ignore stop/abort errors if recognizer already stopped
        }
    }

    function createRecognitionInstance() {
        const rec = new SpeechRecognitionClass();
        rec.continuous = true;
        rec.interimResults = true;
        rec.maxAlternatives = 1;
        rec.lang = FIXED_VOICE_LANG;

        rec.onstart = () => {
            if (state.recognition !== rec) return;
            state.isStartingMic = false;
            state.isListening = true;
            state.manualStopRequested = false;
            state.hasAudioStarted = false;
            state.hasSpeechStarted = false;
            state.gotTranscriptResult = false;
            state.lastRecognitionError = "";
            showAlert("");
            interimBox.hidden = false;
            interimText.textContent = "Listening...";
            setMicUI("listening", "Microphone recording... Speak clearly");

            clearMicTimers();
            state.noVoiceTimer = window.setTimeout(() => {
                if (state.recognition !== rec || !state.isListening || state.gotTranscriptResult) return;
                const detail = !state.hasAudioStarted
                    ? "Browser microphone audio stream did not start yet. Check Chrome site microphone permissions and close any conflicting apps."
                    : "Microphone is open, but no voice was detected yet. Check Chrome's address-bar mic selector (choose your active Microphone Array, not an offline Bluetooth headset) and speak closer to your mic.";
                showAlert(detail, "warn");
            }, 6000);
        };

        rec.onaudiostart = () => {
            if (state.recognition !== rec) return;
            state.hasAudioStarted = true;
            if (state.isListening && !state.hasSpeechStarted) {
                setMicUI("listening", "Microphone active — speak your answer");
            }
        };

        rec.onspeechstart = () => {
            if (state.recognition !== rec) return;
            state.hasSpeechStarted = true;
            setMicUI("listening", "Hearing your voice... Speak clearly");
        };

        rec.onresult = (event) => {
            if (state.recognition !== rec) return;
            state.gotTranscriptResult = true;
            if (state.noVoiceTimer !== null) {
                window.clearTimeout(state.noVoiceTimer);
                state.noVoiceTimer = null;
            }
            showAlert("");

            let finalChunk = "";
            let interimChunk = "";

            for (let i = event.resultIndex; i < event.results.length; i += 1) {
                const res = event.results[i];
                const piece = res[0] ? res[0].transcript : "";
                if (res.isFinal) {
                    finalChunk += `${piece.trim()} `;
                } else {
                    interimChunk += piece;
                }
            }

            if (finalChunk.trim()) {
                const existing = state.transcript.trim();
                state.transcript = existing ? `${existing} ${finalChunk.trim()}` : finalChunk.trim();
                renderTranscript();
            }

            interimText.textContent = interimChunk.trim() || "Listening...";
        };

        rec.onnomatch = () => {
            if (state.recognition !== rec) return;
            showAlert("Speech was unclear and could not be matched. Please speak clearly closer to your microphone.", "warn");
        };

        rec.onerror = (event) => {
            if (state.recognition !== rec) return;
            clearMicTimers();
            state.isStartingMic = false;
            state.isListening = false;
            state.lastRecognitionError = event.error || "unknown";
            interimBox.hidden = true;

            switch (event.error) {
                case "not-allowed":
                case "service-not-allowed":
                    setMicUI("idle", "Microphone permission denied");
                    showAlert(
                        "Microphone permission was denied. Please allow microphone access in your browser site settings and click 'Start Speaking' to continue.",
                        "error"
                    );
                    break;
                case "no-speech":
                    setMicUI("idle", "No speech detected");
                    showAlert(
                        "No speech was detected. Please check your microphone input device in Chrome and click 'Start Speaking' to speak clearly.",
                        "warn"
                    );
                    break;
                case "audio-capture":
                    setMicUI("idle", "No microphone detected");
                    showAlert(
                        "No working microphone was detected on this device. Please connect or enable a microphone and try again.",
                        "error"
                    );
                    break;
                case "network":
                    setMicUI("idle", "Speech network error");
                    showAlert(
                        "Browser speech recognition failed due to a network error. Please verify your internet connection and click 'Start Speaking' to retry.",
                        "error"
                    );
                    break;
                case "aborted":
                    setMicUI("idle", "Stopped recording");
                    break;
                default:
                    setMicUI("idle", "Speech recognition paused");
                    showAlert(
                        `Speech recognition encountered an issue (${event.error}). Please click 'Start Speaking' to try again.`,
                        "warn"
                    );
            }
        };

        rec.onend = () => {
            if (state.recognition !== rec) return;
            clearMicTimers();
            state.isStartingMic = false;
            state.isListening = false;
            interimBox.hidden = true;

            if (!state.submittedCurrent && !state.manualStopRequested && !state.gotTranscriptResult && !state.lastRecognitionError) {
                setMicUI("idle", "No voice captured — click Start Speaking to retry");
                showAlert(
                    "Speech recognition stopped before capturing any voice. Check Chrome's address-bar mic selector or restart Chrome if the browser speech service stalled.",
                    "warn"
                );
            } else if (!state.submittedCurrent && (micStatusText.textContent.includes("recording") || micStatusText.textContent.includes("Hearing") || micStatusText.textContent.includes("Microphone active"))) {
                setMicUI("idle", "Recording stopped — review your transcript and submit");
            } else {
                startSpeakingBtn.disabled = state.submittedCurrent;
                stopSpeakingBtn.disabled = true;
            }
        };

        return rec;
    }

    if (!SpeechRecognitionClass) {
        startSpeakingBtn.disabled = true;
        stopSpeakingBtn.disabled = true;
        retryAnswerBtn.disabled = true;
        submitAnswerBtn.disabled = true;
        setMicUI("idle", "Speech recognition unsupported in this browser");
        showAlert(
            "Web Speech API is not supported in this browser. Voice interviews require a compatible browser with an active internet connection (Google Chrome or Microsoft Edge recommended).",
            "error"
        );
    } else {
        state.recognition = createRecognitionInstance();

        startSpeakingBtn.addEventListener("click", () => {
            if (state.submittedCurrent || state.isListening || state.isStartingMic) return;
            state.isStartingMic = true;
            state.manualStopRequested = false;
            stopTTS();
            clearMicTimers();
            setMicUI("idle", "Starting microphone...");

            // Small delay lets TTS audio release before starting a fresh SpeechRecognition session
            state.micStartTimer = window.setTimeout(() => {
                state.micStartTimer = null;
                if (state.submittedCurrent) {
                    state.isStartingMic = false;
                    return;
                }
                const freshRec = createRecognitionInstance();
                state.recognition = freshRec;
                try {
                    freshRec.start();
                } catch (err) {
                    state.isStartingMic = false;
                    setMicUI("idle", "Microphone reset — click Start Speaking");
                    showAlert("Microphone was resetting. Please click 'Start Speaking' again.", "warn");
                }
            }, 120);
        });

        stopSpeakingBtn.addEventListener("click", () => {
            if (state.isListening || state.isStartingMic) {
                stopActiveRecognition(false);
            }
        });
    }

    // -----------------------------------------------------------------------
    // Retry, Submission & Next Question Flow
    // -----------------------------------------------------------------------
    renderTranscript();

    retryAnswerBtn.addEventListener("click", () => {
        if (state.submittedCurrent || !state.recognition) return;
        stopActiveRecognition(true);
        state.isListening = false;
        state.transcript = "";
        interimText.textContent = "";
        interimBox.hidden = true;
        renderTranscript();
        showAlert("Spoken transcript cleared. Click 'Start Speaking' to record a fresh answer.", "info");
        setMicUI("idle", "Ready to listen");
    });

    function renderList(listEl, items) {
        listEl.innerHTML = "";
        (items || []).forEach((item) => {
            const li = document.createElement("li");
            li.textContent = item;
            listEl.appendChild(li);
        });
    }

    function showEvaluation(data) {
        const ev = data.evaluation;
        evalSummaryEl.textContent = ev.summary;
        evalOverallScoreEl.textContent = `${ev.overall_score}%`;

        scoreRelevanceEl.textContent = `${ev.relevance}%`;
        scoreCoverageEl.textContent = `${ev.coverage}%`;
        scoreStructureEl.textContent = `${ev.structure}%`;
        scoreClarityEl.textContent = `${ev.clarity}%`;

        barRelevanceEl.style.width = `${ev.relevance}%`;
        barCoverageEl.style.width = `${ev.coverage}%`;
        barStructureEl.style.width = `${ev.structure}%`;
        barClarityEl.style.width = `${ev.clarity}%`;

        renderList(positivePointsList, ev.positive_points);
        renderList(improvementsList, ev.improvements);
        evalSuggestionEl.textContent = ev.suggestion;
        if (sampleAnswerBox && evalSampleAnswerEl) {
            const sampleText = (ev.sample_answer || "").trim();
            evalSampleAnswerEl.textContent = sampleText;
            sampleAnswerBox.hidden = !sampleText;
        }

        state.isCompleted = Boolean(data.is_completed);
        state.resultUrl = data.result_url || "/result";

        nextQuestionBtn.textContent = state.isCompleted
            ? "View Final Results →"
            : "Next Question →";

        updateProgressUI(state.questionNumber, state.totalQuestions, state.questionNumber);
        feedbackPanel.hidden = false;
        feedbackPanel.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

    async function fetchJsonWithTimeout(url, options = {}, timeoutMs = 28000) {
        const controller = new AbortController();
        const timerId = setTimeout(() => controller.abort(), timeoutMs);
        try {
            const response = await fetch(url, {
                ...options,
                signal: controller.signal,
            });
            const rawText = await response.text();
            let payload = {};
            if (rawText) {
                try {
                    payload = JSON.parse(rawText);
                } catch (_) {
                    payload = {};
                }
            }
            return { response, payload };
        } finally {
            clearTimeout(timerId);
        }
    }

    submitAnswerBtn.addEventListener("click", async () => {
        if (state.submittedCurrent || state.isSubmitting) return;

        if (state.isListening || state.isStartingMic) {
            const liveInterim = (interimText.textContent || "").trim();
            if (liveInterim && liveInterim !== "Listening...") {
                state.transcript = state.transcript
                    ? `${state.transcript} ${liveInterim}`
                    : liveInterim;
                renderTranscript();
            }
            stopActiveRecognition(false);
            state.isListening = false;
            interimText.textContent = "";
            interimBox.hidden = true;
        }
        stopTTS();

        const answerText = state.transcript.trim();
        if (!answerText) {
            showAlert(
                "No spoken answer recorded yet. Please click 'Start Speaking', answer the question using your microphone, and then submit.",
                "error"
            );
            return;
        }

        state.isSubmitting = true;
        showAlert("");
        submitAnswerBtn.disabled = true;
        submitAnswerBtn.textContent = "Preparing Feedback...";
        startSpeakingBtn.disabled = true;
        stopSpeakingBtn.disabled = true;
        retryAnswerBtn.disabled = true;
        setMicUI("idle", "Preparing feedback...");

        try {
            const { response, payload } = await fetchJsonWithTimeout(
                state.answerUrl,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRF-Token": state.csrfToken,
                        "X-Requested-With": "XMLHttpRequest",
                    },
                    body: JSON.stringify({
                        session_id: state.sessionId,
                        question_id: state.questionId,
                        answer_text: answerText,
                    }),
                },
                28000
            );

            if (!response.ok || !payload.evaluation) {
                showAlert(
                    payload.error || "Could not evaluate your answer. Please click Submit to retry.",
                    "error"
                );
                submitAnswerBtn.disabled = false;
                submitAnswerBtn.textContent = "Submit Answer for Evaluation";
                startSpeakingBtn.disabled = !state.recognition;
                retryAnswerBtn.disabled = !state.recognition;
                setMicUI("idle", "Evaluation failed — ready to retry");
                return;
            }

            state.submittedCurrent = true;
            submitAnswerBtn.textContent = "Answer Evaluated";
            setMicUI("idle", "Feedback ready");
            showEvaluation(payload);
        } catch (err) {
            const isTimeout = err && err.name === "AbortError";
            showAlert(
                isTimeout
                    ? "Feedback preparation timed out. Please click Submit Answer for Evaluation to retry."
                    : "Network error while submitting your answer. Please verify the server is running and click Submit to retry.",
                "error"
            );
            submitAnswerBtn.disabled = false;
            submitAnswerBtn.textContent = "Submit Answer for Evaluation";
            startSpeakingBtn.disabled = !state.recognition;
            retryAnswerBtn.disabled = !state.recognition;
            setMicUI("idle", isTimeout ? "Timed out — ready to retry" : "Connection error — ready to retry");
        } finally {
            state.isSubmitting = false;
        }
    });

    nextQuestionBtn.addEventListener("click", async () => {
        if (state.isLoadingNext) return;
        if (state.isCompleted) {
            window.location.href = state.resultUrl;
            return;
        }

        state.isLoadingNext = true;
        nextQuestionBtn.disabled = true;
        nextQuestionBtn.textContent = "Loading Next Question...";

        try {
            const url = `${state.questionUrl}?session_id=${encodeURIComponent(state.sessionId)}&format=json`;
            const { response, payload: data } = await fetchJsonWithTimeout(
                url,
                {
                    headers: {
                        "Accept": "application/json",
                        "X-Requested-With": "XMLHttpRequest",
                    },
                },
                22000
            );

            if (!response.ok) {
                showAlert(data.error || "Unable to load the next question. Please retry.", "error");
                nextQuestionBtn.disabled = false;
                nextQuestionBtn.textContent = state.isCompleted ? "View Complete Results →" : "Next Question →";
                return;
            }

            if (data.completed) {
                window.location.href = data.result_url;
                return;
            }

            state.questionId = data.question.id;
            state.questionNumber = data.question_number;
            state.totalQuestions = data.total_questions;
            state.submittedCurrent = false;
            state.isSubmitting = false;
            state.transcript = "";

            questionBadge.textContent = data.question.is_followup
                ? `Question ${data.question_number} • Follow-Up`
                : `Question ${data.question_number}`;
            questionTextEl.textContent = data.question.text;
            updateProgressUI(data.question_number, data.total_questions, data.question_number - 1);

            interimText.textContent = "";
            interimBox.hidden = true;
            renderTranscript();
            showAlert("");

            feedbackPanel.hidden = true;
            nextQuestionBtn.disabled = false;
            nextQuestionBtn.textContent = "Next Question →";
            retryAnswerBtn.disabled = !state.recognition;
            submitAnswerBtn.disabled = !state.recognition;
            submitAnswerBtn.textContent = "Submit Answer for Evaluation";

            setMicUI("idle", state.recognition ? "Ready to listen" : "Speech recognition unsupported in this browser");

            window.scrollTo({ top: 0, behavior: "smooth" });
            speakQuestion(data.question.text);
        } catch (err) {
            const isTimeout = err && err.name === "AbortError";
            showAlert(
                isTimeout
                    ? "Loading the next question timed out. Please click Next Question to retry."
                    : "Could not fetch the next question. Please check your connection and retry.",
                "error"
            );
            nextQuestionBtn.disabled = false;
            nextQuestionBtn.textContent = state.isCompleted ? "View Complete Results →" : "Next Question →";
        } finally {
            state.isLoadingNext = false;
        }
    });

    window.addEventListener("beforeunload", () => {
        stopTTS();
        audioBlobCache.forEach((url) => URL.revokeObjectURL(url));
        audioBlobCache.clear();
        if (state.isListening || state.isStartingMic) {
            stopActiveRecognition(true);
        }
    });
});
