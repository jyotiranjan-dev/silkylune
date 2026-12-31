/* Silkylune progressive enhancement script.
 * Safe rendering only: never uses innerHTML with user input.
 */
(function () {
  "use strict";

  document.documentElement.classList.add("js-enabled");

  const srAnnouncer = document.getElementById("sr-announcer");
  const toastEl = document.getElementById("toast");
  let toastTimer = null;

  function announce(message) {
    if (srAnnouncer) {
      srAnnouncer.textContent = "";
      window.setTimeout(function () {
        srAnnouncer.textContent = message;
      }, 20);
    }
    if (toastEl) {
      toastEl.textContent = message;
      toastEl.hidden = false;
      if (toastTimer) window.clearTimeout(toastTimer);
      toastTimer = window.setTimeout(function () {
        toastEl.hidden = true;
      }, 2800);
    }
  }

  /* ---------- Mobile menu dismissal ---------- */
  const mobileMenu = document.querySelector(".mobile-menu");
  if (mobileMenu) {
    mobileMenu.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        mobileMenu.removeAttribute("open");
      });
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && mobileMenu.hasAttribute("open")) {
        mobileMenu.removeAttribute("open");
      }
    });
  }

  /* ---------- Copy buttons ---------- */
  function copyText(text, successMsg) {
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(
        function () {
          announce(successMsg || "Copied.");
        },
        function () {
          fallbackCopy(text, successMsg);
        }
      );
    } else {
      fallbackCopy(text, successMsg);
    }
  }

  function fallbackCopy(text, successMsg) {
    const temp = document.createElement("textarea");
    temp.value = text;
    temp.setAttribute("readonly", "");
    temp.style.position = "fixed";
    temp.style.left = "-9999px";
    document.body.appendChild(temp);
    temp.select();
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (_) {
      ok = false;
    }
    document.body.removeChild(temp);
    announce(ok ? (successMsg || "Copied.") : "Could not copy automatically. Please select and copy the text.");
  }

  document.querySelectorAll("[data-copy-target]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      const selector = btn.getAttribute("data-copy-target");
      const target = selector ? document.querySelector(selector) : null;
      if (!target) return;
      const value = "value" in target ? target.value : (target.textContent || "");
      copyText(value, btn.getAttribute("data-copy-message") || "Link copied.");
    });
  });

  /* ---------- Share screen: editable WhatsApp text + Web Share API ---------- */
  const shareMsgInput = document.getElementById("share-message-input");
  const whatsappBtn = document.getElementById("whatsapp-share-btn");
  if (shareMsgInput && whatsappBtn) {
    const baseShareUrl = shareMsgInput.getAttribute("data-share-url") || "";
    const updateWhatsapp = function () {
      let text = shareMsgInput.value.trim();
      if (!text) {
        text = "I made a little surprise for you: " + baseShareUrl;
      } else if (baseShareUrl && text.indexOf(baseShareUrl) === -1) {
        text = text + " " + baseShareUrl;
      }
      whatsappBtn.setAttribute("href", "https://wa.me/?text=" + encodeURIComponent(text));
    };
    shareMsgInput.addEventListener("input", updateWhatsapp);
    updateWhatsapp();
  }

  const nativeShareBtn = document.getElementById("native-share-btn");
  if (nativeShareBtn && typeof navigator.share === "function") {
    nativeShareBtn.hidden = false;
    nativeShareBtn.addEventListener("click", function () {
      const url = nativeShareBtn.getAttribute("data-share-url") || "";
      const text = shareMsgInput ? shareMsgInput.value.trim() : ("I made a little surprise for you: " + url);
      navigator
        .share({
          title: nativeShareBtn.getAttribute("data-share-title") || "A little surprise for you",
          text: text,
          url: url,
        })
        .catch(function () {
          // User dismissed or share unavailable — no harsh error.
        });
    });
  }

  /* ---------- Homepage interactive hero theme switcher ---------- */
  const heroFrame = document.getElementById("hero-preview-frame");
  const heroLabel = document.getElementById("hero-theme-label");
  const heroCta = document.getElementById("hero-preview-cta");
  const heroUseCta = document.getElementById("hero-use-cta");
  const heroSwatches = Array.from(document.querySelectorAll(".hero-swatch"));
  if (heroFrame && heroSwatches.length) {
    const heroScenes = Array.from(document.querySelectorAll("[data-hero-theme-scene]"));
    heroSwatches.forEach(function (btn) {
      btn.addEventListener("click", function () {
        const themeId = btn.getAttribute("data-hero-theme") || "midnight-galaxy";
        const themeName = btn.getAttribute("data-hero-name") || "Midnight Galaxy";
        const layoutCls = btn.getAttribute("data-hero-layout") || "layout-orbital";
        const previewHref = btn.getAttribute("data-hero-preview-href") || "/preview?demo=1";

        Array.from(heroFrame.classList).forEach(function (cls) {
          if (cls.startsWith("theme-") || cls.startsWith("layout-")) {
            heroFrame.classList.remove(cls);
          }
        });
        heroFrame.classList.add("theme-" + themeId, layoutCls);

        heroScenes.forEach(function (slot) {
          slot.classList.toggle("is-active", slot.getAttribute("data-hero-theme-scene") === themeId);
        });
        heroSwatches.forEach(function (s) {
          s.classList.toggle("is-active", s === btn);
        });
        if (heroLabel) heroLabel.textContent = themeName + " · Live animation";
        if (heroCta) heroCta.setAttribute("href", previewHref);
        if (heroUseCta) heroUseCta.setAttribute("href", "/create?theme=" + encodeURIComponent(themeId));
      });
    });
  }

  /* ---------- Confirmation dialog for destructive admin actions ---------- */
  document.querySelectorAll("[data-confirm]").forEach(function (el) {
    el.addEventListener("click", function (event) {
      const msg = el.getAttribute("data-confirm");
      if (msg && !window.confirm(msg)) {
        event.preventDefault();
      }
    });
  });

  /* ---------- Admin show/hide password toggle ---------- */
  const toggleAdminPw = document.getElementById("toggle-admin-password");
  const adminPwInput = document.getElementById("admin_pass");
  if (toggleAdminPw && adminPwInput) {
    toggleAdminPw.addEventListener("click", function () {
      const reveal = adminPwInput.type === "password";
      adminPwInput.type = reveal ? "text" : "password";
      toggleAdminPw.textContent = reveal ? "Hide" : "Show";
      toggleAdminPw.setAttribute("aria-pressed", reveal ? "true" : "false");
      toggleAdminPw.setAttribute("aria-label", reveal ? "Hide password" : "Show password");
    });
  }

  /* ---------- Greeting creator wizard ---------- */
  const creatorForm = document.getElementById("creator-form");
  const creatorDataEl = document.getElementById("creator-data");
  if (creatorForm && creatorDataEl) {
    let catalog = { themes: {}, presets: [], limits: {} };
    try {
      catalog = JSON.parse(creatorDataEl.textContent || "{}");
    } catch (_) {
      catalog = { themes: {}, presets: [], limits: {} };
    }
    const presets = Array.isArray(catalog.presets) ? catalog.presets : [];

    const panels = Array.from(creatorForm.querySelectorAll(".creator-panel"));
    const stepButtons = Array.from(document.querySelectorAll("[data-step-indicator]"));
    const creatorLayout = document.getElementById("creator-layout");
    const wizardStatus = document.getElementById("wizard-status");
    const TOTAL_STEPS = 3;
    const STEP_NAMES = { 1: "Details", 2: "Theme", 3: "Review" };
    let currentStep = 1;

    const recipientInput = document.getElementById("recipient_name");
    const senderInput = document.getElementById("sender_name");
    const messageInput = document.getElementById("message");
    const noteInput = document.getElementById("personal_note");
    const quoteInput = document.getElementById("final_quote");
    const liveStage = document.getElementById("live-preview-stage");
    const previewSticky = document.getElementById("preview-sticky");
    const peekToggle = document.getElementById("preview-peek-toggle");
    const peekText = document.getElementById("preview-peek-text");
    const peekAction = document.getElementById("preview-peek-action");
    const modeToggles = Array.from(document.querySelectorAll("[data-preview-mode-toggle]"));

    function updateCharCounts() {
      document.querySelectorAll("[data-count-for]").forEach(function (counter) {
        const id = counter.getAttribute("data-count-for");
        const field = id ? document.getElementById(id) : null;
        if (!field) return;
        const max = field.getAttribute("maxlength") || "";
        counter.textContent = field.value.length + (max ? "/" + max : "");
      });
    }

    function selectedThemeId() {
      const checked = creatorForm.querySelector('input[name="template_id"]:checked');
      return checked ? checked.value : "midnight-galaxy";
    }

    function updatePreview() {
      const name = (recipientInput && recipientInput.value.trim()) || "Friend";
      const sender = senderInput ? senderInput.value.trim() : "";
      const rawMessage = messageInput ? messageInput.value.trim() : "";
      const msg = rawMessage || "Your thoughtful message will appear right here.";
      const note = noteInput ? noteInput.value.trim() : "";
      const quote = quoteInput ? quoteInput.value.trim() : "";
      const themeId = selectedThemeId();
      const tMeta = catalog.themes && catalog.themes[themeId];
      const themeName = tMeta ? tMeta.name : "Midnight Galaxy";

      const lpOpenName = document.getElementById("lp-opening-name");
      const lpHeadName = document.getElementById("lp-headline-name");
      const lpMsg = document.getElementById("lp-message");
      const lpNote = document.getElementById("lp-note");
      const lpSender = document.getElementById("lp-sender");
      const lpQuote = document.getElementById("lp-quote");

      if (lpOpenName) lpOpenName.textContent = name;
      if (lpHeadName) lpHeadName.textContent = name;
      if (lpMsg) lpMsg.textContent = msg;
      if (lpNote) {
        lpNote.textContent = note;
        lpNote.hidden = !note;
      }
      if (lpSender) {
        lpSender.textContent = sender ? "— " + sender : "";
        lpSender.hidden = !sender;
      }
      if (lpQuote) {
        lpQuote.textContent = quote;
        lpQuote.hidden = !quote;
      }

      if (liveStage) {
        Array.from(liveStage.classList).forEach(function (cls) {
          if (cls.startsWith("theme-") || cls.startsWith("layout-")) {
            liveStage.classList.remove(cls);
          }
        });
        liveStage.classList.add("theme-" + themeId);
        if (tMeta && tMeta.layout_style) {
          liveStage.classList.add("layout-" + tMeta.layout_style);
        }
        liveStage.querySelectorAll("[data-lp-scene]").forEach(function (layer) {
          layer.classList.toggle("is-active", layer.getAttribute("data-lp-scene") === themeId);
        });
        liveStage.querySelectorAll("[data-lp-emblem]").forEach(function (layer) {
          layer.classList.toggle("is-active", layer.getAttribute("data-lp-emblem") === themeId);
        });

        const starEl = creatorForm.querySelector('input[name="effect_starlight"]');
        const glowEl = creatorForm.querySelector('input[name="effect_reveal_glow"]');
        const sparkleEl = creatorForm.querySelector('input[name="effect_floating_sparkles"]');
        liveStage.setAttribute("data-starlight", starEl && starEl.checked ? "1" : "0");
        liveStage.setAttribute("data-glow", glowEl && glowEl.checked ? "1" : "0");
        liveStage.setAttribute("data-sparkles", sparkleEl && sparkleEl.checked ? "1" : "0");
      }

      if (peekText) {
        peekText.textContent = "For " + name + " · " + themeName;
      }
      if (previewSticky && tMeta && tMeta.accent) {
        previewSticky.style.setProperty("--peek-accent", tMeta.accent);
      }

      const soundEl = creatorForm.querySelector('input[name="effect_sound_enabled"]');
      const soundOn = Boolean(soundEl && soundEl.checked);

      const rvRecipient = document.getElementById("review-recipient");
      const rvTheme = document.getElementById("review-theme");
      const rvSender = document.getElementById("review-sender");
      const rvSound = document.getElementById("review-sound");
      const rvLength = document.getElementById("review-message-length");
      const rvPreview = document.getElementById("review-message-preview");
      const factRecipient = document.getElementById("fact-recipient");
      const factTheme = document.getElementById("fact-theme");
      const factSound = document.getElementById("fact-sound");

      if (rvRecipient) rvRecipient.textContent = (recipientInput && recipientInput.value.trim()) || "Not set";
      if (rvTheme) rvTheme.textContent = themeName;
      if (rvSender) rvSender.textContent = sender || "Anonymous";
      if (rvSound) rvSound.textContent = soundOn ? "Offered (off by default)" : "Off";
      if (rvLength) rvLength.textContent = rawMessage.length + " characters";
      if (rvPreview) rvPreview.textContent = rawMessage || "Your message will appear here.";
      if (factRecipient) factRecipient.textContent = name;
      if (factTheme) factTheme.textContent = themeName;
      if (factSound) factSound.textContent = soundOn ? "Optional chime" : "Off";

      updateCharCounts();
    }

    function setPreviewMode(mode) {
      if (!liveStage) return;
      liveStage.setAttribute("data-mode", mode);
      const label = mode === "opening" ? "Show greeting" : "Show opening";
      modeToggles.forEach(function (btn) {
        btn.textContent = label;
      });
    }

    modeToggles.forEach(function (btn) {
      btn.addEventListener("click", function () {
        if (!liveStage) return;
        const current = liveStage.getAttribute("data-mode");
        setPreviewMode(current === "opening" ? "revealed" : "opening");
      });
    });

    function setPeekOpen(open) {
      if (!previewSticky || !peekToggle) return;
      previewSticky.classList.toggle("is-open", open);
      peekToggle.setAttribute("aria-expanded", open ? "true" : "false");
      if (peekAction) peekAction.textContent = open ? "Close" : "Preview";
    }

    if (peekToggle && previewSticky) {
      peekToggle.addEventListener("click", function () {
        setPeekOpen(!previewSticky.classList.contains("is-open"));
      });
      document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && previewSticky.classList.contains("is-open")) {
          setPeekOpen(false);
          peekToggle.focus();
        }
      });
    }

    function showStep(step) {
      currentStep = Math.max(1, Math.min(TOTAL_STEPS, step));
      if (creatorLayout) {
        creatorLayout.setAttribute("data-active-step", String(currentStep));
      }
      panels.forEach(function (panel) {
        const s = Number(panel.getAttribute("data-step"));
        panel.classList.toggle("is-current", s === currentStep);
      });
      stepButtons.forEach(function (btn) {
        const s = Number(btn.getAttribute("data-step-indicator"));
        const isCurrent = s === currentStep;
        btn.classList.toggle("is-active", isCurrent);
        btn.classList.toggle("is-complete", s < currentStep);
        if (isCurrent) {
          btn.setAttribute("aria-current", "step");
        } else {
          btn.removeAttribute("aria-current");
        }
      });
      if (wizardStatus) {
        wizardStatus.textContent = "Step " + currentStep + " of " + TOTAL_STEPS + " · " + STEP_NAMES[currentStep];
      }
      setPeekOpen(false);
      setPreviewMode("revealed");
      updatePreview();
      window.scrollTo({ top: 0, behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    }

    function validateStep(step) {
      if (step === 1) {
        if (!recipientInput || !recipientInput.value.trim()) {
          if (recipientInput) {
            recipientInput.setAttribute("aria-invalid", "true");
            recipientInput.focus();
          }
          announce("Please enter a recipient name.");
          return false;
        }
        if (recipientInput) recipientInput.removeAttribute("aria-invalid");
        if (!messageInput || !messageInput.value.trim()) {
          if (messageInput) {
            messageInput.setAttribute("aria-invalid", "true");
            messageInput.focus();
          }
          announce("Please enter a message or use an idea below.");
          return false;
        }
        if (messageInput) messageInput.removeAttribute("aria-invalid");
      }
      return true;
    }

    [recipientInput, messageInput].forEach(function (field) {
      if (field) {
        field.addEventListener("input", function () {
          if (field.value.trim()) field.removeAttribute("aria-invalid");
        });
      }
    });

    creatorForm.querySelectorAll("[data-next-step]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const target = Number(btn.getAttribute("data-next-step"));
        if (target > currentStep && !validateStep(currentStep)) return;
        showStep(target);
      });
    });

    creatorForm.querySelectorAll("[data-prev-step]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        showStep(Number(btn.getAttribute("data-prev-step")));
      });
    });

    // Completed steps in the stepper jump straight back to that step.
    stepButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        const target = Number(btn.getAttribute("data-step-indicator"));
        if (target === currentStep) return;
        if (target < currentStep) {
          showStep(target);
          return;
        }
        if (target === currentStep + 1 && validateStep(currentStep)) {
          showStep(target);
        }
      });
    });

    creatorForm.addEventListener("input", updatePreview);
    creatorForm.addEventListener("change", updatePreview);

    creatorForm.addEventListener("submit", function (event) {
      const submitter = event.submitter;
      const isCreate = !submitter || !submitter.hasAttribute("formaction");
      if (isCreate && !validateStep(1)) {
        event.preventDefault();
        showStep(1);
        return;
      }
      const createBtn = document.getElementById("create-submit-btn");
      if (isCreate && createBtn) {
        createBtn.disabled = true;
        createBtn.textContent = "Creating...";
      }
    });

    // One suggestion at a time: tone chips filter the pool, "Next idea" cycles it.
    const suggestionTray = document.getElementById("suggestion-tray");
    const suggestionLabel = document.getElementById("suggestion-label");
    const suggestionTone = document.getElementById("suggestion-tone");
    const suggestionText = document.getElementById("suggestion-text");
    const suggestionCount = document.getElementById("suggestion-count");
    const suggestionUse = document.getElementById("suggestion-use");
    const suggestionNext = document.getElementById("suggestion-next");
    const toneFilters = document.getElementById("tone-filters");
    let suggestionToneFilter = "All";
    let suggestionIndex = 0;

    function filteredSuggestions() {
      return presets.filter(function (p) {
        return suggestionToneFilter === "All" || p.tone === suggestionToneFilter;
      });
    }

    function renderSuggestion() {
      if (!suggestionTray) return;
      const list = filteredSuggestions();
      if (!list.length) {
        suggestionTray.hidden = true;
        return;
      }
      suggestionTray.hidden = false;
      suggestionIndex = ((suggestionIndex % list.length) + list.length) % list.length;
      const item = list[suggestionIndex];
      if (suggestionLabel) suggestionLabel.textContent = item.label || "";
      if (suggestionTone) suggestionTone.textContent = item.tone || "";
      if (suggestionText) suggestionText.textContent = item.text || "";
      if (suggestionCount) suggestionCount.textContent = suggestionIndex + 1 + " of " + list.length;
      if (suggestionNext) suggestionNext.disabled = list.length < 2;
    }

    if (toneFilters) {
      toneFilters.querySelectorAll(".tone-chip").forEach(function (chip) {
        chip.addEventListener("click", function () {
          suggestionToneFilter = chip.getAttribute("data-tone") || "All";
          toneFilters.querySelectorAll(".tone-chip").forEach(function (c) {
            const active = c === chip;
            c.classList.toggle("is-active", active);
            c.setAttribute("aria-pressed", active ? "true" : "false");
          });
          suggestionIndex = 0;
          renderSuggestion();
        });
      });
    }

    if (suggestionNext) {
      suggestionNext.addEventListener("click", function () {
        suggestionIndex += 1;
        renderSuggestion();
      });
    }

    if (suggestionUse) {
      suggestionUse.addEventListener("click", function () {
        const list = filteredSuggestions();
        const item = list[suggestionIndex];
        if (!item) return;
        if (messageInput) {
          messageInput.value = item.text || "";
          messageInput.focus();
        }
        if (quoteInput && (!quoteInput.value.trim() || quoteInput.getAttribute("data-from-preset") === "1")) {
          quoteInput.value = item.quote || "";
          quoteInput.setAttribute("data-from-preset", "1");
        }
        updatePreview();
        announce("Idea added to your message. Make it yours.");
      });
    }

    if (quoteInput) {
      quoteInput.addEventListener("input", function () {
        quoteInput.setAttribute("data-from-preset", "0");
      });
    }

    let initialStep = 1;
    const hasErrors = Boolean(document.querySelector(".alert-danger, .field-error"));
    if (hasErrors) {
      const moreFields = document.getElementById("more-fields");
      if (moreFields && document.querySelector("#err-personal_note, #err-final_quote")) {
        moreFields.open = true;
      }
      const step1Err = document.querySelector("#err-occasion, #err-recipient_name, #err-sender_name, #err-message, #err-personal_note, #err-final_quote");
      const step2Err = document.querySelector("#err-template_id");
      if (!step1Err && step2Err) {
        initialStep = 2;
      }
    }
    showStep(initialStep);
  }

  /* ---------- Full preview back button preserves form state when opened from POST ---------- */
  const previewBackBtn = document.getElementById("preview-back-btn");
  if (previewBackBtn && document.referrer) {
    try {
      const refUrl = new URL(document.referrer);
      if (refUrl.origin === window.location.origin && refUrl.pathname === "/create" && window.history.length > 1) {
        previewBackBtn.addEventListener("click", function (event) {
          event.preventDefault();
          window.history.back();
        });
      }
    } catch (_) {
      // Keep default href fallback.
    }
  }

  /* ---------- Recipient reveal & replay ---------- */
  const recipientShell = document.getElementById("recipient-experience");
  if (recipientShell) {
    const openBtn = document.getElementById("open-surprise-btn");
    const replayBtn = document.getElementById("replay-surprise-btn");

    if (replayBtn) {
      replayBtn.hidden = false;
    }

    if (openBtn) {
      openBtn.addEventListener("click", function (event) {
        event.preventDefault();
        recipientShell.setAttribute("data-opened", "true");
        const headline = recipientShell.querySelector(".recipient-headline");
        if (headline) {
          headline.setAttribute("tabindex", "-1");
          headline.focus({ preventScroll: true });
        }
      });
    }

    if (replayBtn) {
      replayBtn.addEventListener("click", function () {
        recipientShell.setAttribute("data-opened", "false");
        if (openBtn) {
          openBtn.focus({ preventScroll: true });
        }
      });
    }

    /* ---------- Opt-in ambient chime (Web Audio API, OFF by default) ---------- */
    const soundBtn = document.getElementById("ambient-sound-btn");
    if (soundBtn) {
      let audioCtx = null;
      let masterGain = null;
      let chimeTimer = null;
      let isPlaying = false;

      const notes = [261.63, 329.63, 392.0, 493.88, 523.25]; // Calm Cmaj7 notes
      let noteIndex = 0;

      function playSoftChime() {
        if (!audioCtx || !masterGain || !isPlaying) return;
        const now = audioCtx.currentTime;
        const osc = audioCtx.createOscillator();
        const env = audioCtx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(notes[noteIndex % notes.length], now);
        noteIndex += 1;

        env.gain.setValueAtTime(0.0001, now);
        env.gain.exponentialRampToValueAtTime(0.08, now + 0.18);
        env.gain.exponentialRampToValueAtTime(0.0001, now + 3.4);

        osc.connect(env);
        env.connect(masterGain);
        osc.start(now);
        osc.stop(now + 3.6);
      }

      function stopAudio() {
        isPlaying = false;
        if (chimeTimer) {
          window.clearInterval(chimeTimer);
          chimeTimer = null;
        }
        if (masterGain && audioCtx) {
          masterGain.gain.setTargetAtTime(0.0001, audioCtx.currentTime, 0.08);
        }
        soundBtn.setAttribute("aria-pressed", "false");
        soundBtn.setAttribute("aria-label", "Turn ambient chime on");
        const label = soundBtn.querySelector(".sound-label");
        if (label) label.textContent = "Sound off";
      }

      function startAudio() {
        const AudioContextClass = window.AudioContext || window.webkitAudioContext;
        if (!AudioContextClass) {
          announce("Ambient audio is not supported in this browser.");
          return;
        }
        if (!audioCtx) {
          audioCtx = new AudioContextClass();
          masterGain = audioCtx.createGain();
          masterGain.gain.setValueAtTime(0.0001, audioCtx.currentTime);
          masterGain.connect(audioCtx.destination);
        }
        if (audioCtx.state === "suspended") {
          audioCtx.resume();
        }
        isPlaying = true;
        masterGain.gain.setTargetAtTime(0.6, audioCtx.currentTime, 0.12);
        playSoftChime();
        chimeTimer = window.setInterval(playSoftChime, 3200);
        soundBtn.setAttribute("aria-pressed", "true");
        soundBtn.setAttribute("aria-label", "Mute ambient chime");
        const label = soundBtn.querySelector(".sound-label");
        if (label) label.textContent = "Sound on";
      }

      soundBtn.addEventListener("click", function () {
        if (isPlaying) {
          stopAudio();
        } else {
          startAudio();
        }
      });

      window.addEventListener("pagehide", stopAudio);
    }
  }
})();
