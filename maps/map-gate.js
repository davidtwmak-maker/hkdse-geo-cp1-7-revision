(function () {
  "use strict";

  const AUTH_STORAGE_KEY = "nplc_hkdse_geo_auth_key_v1";
  const HUB_URL = new URL("../../", window.location.href).href;

  document.documentElement.style.visibility = "hidden";

  function b64ToBytes(b64) {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) {
      bytes[i] = bin.charCodeAt(i);
    }
    return bytes;
  }

  function redirectToGate() {
    try {
      localStorage.removeItem(AUTH_STORAGE_KEY);
    } catch {}
    try {
      if (window.top && window.top !== window) {
        window.top.location.replace(HUB_URL);
        return;
      }
    } catch {}
    window.location.replace(HUB_URL);
  }

  async function verifyAccess() {
    if (!window.crypto || !window.crypto.subtle) {
      redirectToGate();
      return;
    }

    let saved;
    try {
      const raw = localStorage.getItem(AUTH_STORAGE_KEY);
      if (!raw) {
        redirectToGate();
        return;
      }
      saved = JSON.parse(raw);
      if (!saved || !saved.salt || !saved.key) {
        redirectToGate();
        return;
      }
    } catch {
      redirectToGate();
      return;
    }

    try {
      const resp = await fetch("../../data.enc.json", { cache: "no-store" });
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      const payload = await resp.json();
      if (saved.salt !== payload.salt) {
        redirectToGate();
        return;
      }
      const aesKey = await window.crypto.subtle.importKey(
        "raw",
        b64ToBytes(saved.key),
        "AES-GCM",
        false,
        ["decrypt"]
      );
      await window.crypto.subtle.decrypt(
        { name: "AES-GCM", iv: b64ToBytes(payload.iv) },
        aesKey,
        b64ToBytes(payload.data)
      );
      document.documentElement.style.visibility = "";
    } catch {
      redirectToGate();
    }
  }

  verifyAccess();
})();
