(function () {
  "use strict";

  const AUTH_STORAGE_KEY = "nplc_hkdse_geo_auth_key_v1";
  const PROGRESS_STORAGE_KEY = "nplc_hkdse_geo_cp1_7_v1";
  let activeRawKeyBytes = null;

  function b64ToBytes(b64) {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) {
      bytes[i] = bin.charCodeAt(i);
    }
    return bytes;
  }

  function bytesToB64(bytes) {
    let bin = "";
    for (let i = 0; i < bytes.length; i++) {
      bin += String.fromCharCode(bytes[i]);
    }
    return btoa(bin);
  }

  async function deriveRawKey(passcode, saltB64, iterations) {
    const normalized = String(passcode || "").trim().toLowerCase();
    const baseKey = await window.crypto.subtle.importKey(
      "raw",
      new TextEncoder().encode(normalized),
      "PBKDF2",
      false,
      ["deriveBits"]
    );
    const bits = await window.crypto.subtle.deriveBits(
      {
        name: "PBKDF2",
        hash: "SHA-256",
        salt: b64ToBytes(saltB64),
        iterations: Number(iterations) || 210000,
      },
      baseKey,
      256
    );
    return new Uint8Array(bits);
  }

  async function decryptWithRawKey(rawKeyBytes, payload) {
    const aesKey = await window.crypto.subtle.importKey(
      "raw",
      rawKeyBytes,
      "AES-GCM",
      false,
      ["decrypt"]
    );
    const plainBuffer = await window.crypto.subtle.decrypt(
      {
        name: "AES-GCM",
        iv: b64ToBytes(payload.iv),
      },
      aesKey,
      b64ToBytes(payload.data)
    );
    return JSON.parse(new TextDecoder().decode(plainBuffer));
  }

  function applySavedTheme() {
    try {
      const raw = localStorage.getItem(PROGRESS_STORAGE_KEY);
      if (!raw) return;
      const saved = JSON.parse(raw);
      if (saved && saved.theme === "dark") {
        document.documentElement.setAttribute("data-theme", "dark");
      }
    } catch {}
  }

  function unlockApp(geoData) {
    window.GEO_DATA = geoData;
    document.getElementById("authGate")?.classList.add("hidden");
    document.getElementById("appShell")?.classList.remove("hidden");
    if (typeof window.initGeoApp === "function") {
      window.initGeoApp();
    }
  }

  window.decryptGeoAsset = async function (url) {
    if (!activeRawKeyBytes) {
      throw new Error("Hub is locked.");
    }
    const resp = await fetch(url, { cache: "no-store" });
    if (!resp.ok) throw new Error("HTTP " + resp.status);
    const payload = await resp.json();
    return decryptWithRawKey(activeRawKeyBytes, payload);
  };

  window.signOutGeoApp = function () {
    activeRawKeyBytes = null;
    try {
      localStorage.removeItem(AUTH_STORAGE_KEY);
    } catch {}
    try {
      delete window.GEO_DATA;
    } catch {
      window.GEO_DATA = undefined;
    }
    window.location.reload();
  };

  function showGateError(msg, disableForm = false) {
    const checking = document.getElementById("gateChecking");
    const formWrap = document.getElementById("gateFormWrap");
    const errEl = document.getElementById("gateError");
    const inputEl = document.getElementById("passcodeInput");
    const submitBtn = document.getElementById("gateSubmitBtn");

    checking?.classList.add("hidden");
    formWrap?.classList.remove("hidden");
    if (errEl) {
      errEl.textContent = msg;
      errEl.classList.remove("hidden");
    }
    if (disableForm) {
      if (inputEl) inputEl.disabled = true;
      if (submitBtn) submitBtn.disabled = true;
    }
  }

  async function boot() {
    applySavedTheme();

    if (!window.crypto || !window.crypto.subtle) {
      showGateError("This browser environment does not support Web Crypto (HTTPS is required).", true);
      return;
    }

    let payload;
    try {
      const resp = await fetch("data.enc.json", { cache: "no-store" });
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      payload = await resp.json();
    } catch {
      showGateError("Unable to load encrypted revision data. Please reload the page.", true);
      return;
    }

    try {
      const savedRaw = localStorage.getItem(AUTH_STORAGE_KEY);
      if (savedRaw) {
        const saved = JSON.parse(savedRaw);
        if (saved && saved.salt === payload.salt && saved.key) {
          const rawKeyBytes = b64ToBytes(saved.key);
          const data = await decryptWithRawKey(rawKeyBytes, payload);
          activeRawKeyBytes = rawKeyBytes;
          unlockApp(data);
          return;
        }
        localStorage.removeItem(AUTH_STORAGE_KEY);
      }
    } catch {
      try {
        localStorage.removeItem(AUTH_STORAGE_KEY);
      } catch {}
    }

    const checking = document.getElementById("gateChecking");
    const formWrap = document.getElementById("gateFormWrap");
    const form = document.getElementById("gateForm");
    const input = document.getElementById("passcodeInput");
    const toggleBtn = document.getElementById("togglePasscodeBtn");
    const errEl = document.getElementById("gateError");
    const submitBtn = document.getElementById("gateSubmitBtn");

    checking?.classList.add("hidden");
    formWrap?.classList.remove("hidden");
    input?.focus();

    toggleBtn?.addEventListener("click", () => {
      if (!input) return;
      const showing = input.type === "text";
      input.type = showing ? "password" : "text";
      toggleBtn.textContent = showing ? "Show" : "Hide";
      toggleBtn.setAttribute("aria-label", showing ? "Show passcode" : "Hide passcode");
    });

    form?.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!input || !submitBtn) return;

      submitBtn.disabled = true;
      submitBtn.textContent = "Unlocking...";
      errEl?.classList.add("hidden");

      try {
        const rawKeyBytes = await deriveRawKey(input.value, payload.salt, payload.iterations);
        const data = await decryptWithRawKey(rawKeyBytes, payload);
        try {
          localStorage.setItem(
            AUTH_STORAGE_KEY,
            JSON.stringify({ salt: payload.salt, key: bytesToB64(rawKeyBytes) })
          );
        } catch {}
        activeRawKeyBytes = rawKeyBytes;
        input.value = "";
        unlockApp(data);
      } catch {
        if (errEl) {
          errEl.textContent = "Incorrect passcode. Please check with your Geography teacher.";
          errEl.classList.remove("hidden");
        }
        submitBtn.disabled = false;
        submitBtn.textContent = "Unlock Revision Hub";
        input.focus();
        input.select();
      }
    });
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
