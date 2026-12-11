#!/usr/bin/env node
/**
 * AES-256-GCM + PBKDF2-SHA256 data packager for HKDSE Geography Revision Hub.
 *
 * Usage:
 *   node scripts/encrypt_data.mjs encrypt "<passcode>" [inputJsPath]
 *   node scripts/encrypt_data.mjs rotate  "<old_passcode>" "<new_passcode>"
 *   node scripts/encrypt_data.mjs verify  "<passcode>"
 */

import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const DEFAULT_JS_PATH = path.join(ROOT, "data.js");
const ENC_JSON_PATH = path.join(ROOT, "data.enc.json");
const ITERATIONS = 210000;

const norm = (pw) => String(pw || "").trim().toLowerCase();

function deriveKey(passcode, salt, iterations = ITERATIONS) {
  const normalized = norm(passcode);
  if (!normalized) {
    throw new Error("Passcode cannot be empty.");
  }
  return crypto.pbkdf2Sync(Buffer.from(normalized, "utf8"), salt, iterations, 32, "sha256");
}

function encryptJson(jsonObj, passcode) {
  const salt = crypto.randomBytes(16);
  const iv = crypto.randomBytes(12);
  const key = deriveKey(passcode, salt, ITERATIONS);
  const cipher = crypto.createCipheriv("aes-256-gcm", key, iv);
  const plaintext = Buffer.from(JSON.stringify(jsonObj), "utf8");
  const encrypted = Buffer.concat([cipher.update(plaintext), cipher.final()]);
  const tag = cipher.getAuthTag();
  return {
    v: 1,
    alg: "AES-256-GCM",
    kdf: "PBKDF2-SHA256",
    iterations: ITERATIONS,
    salt: salt.toString("base64"),
    iv: iv.toString("base64"),
    data: Buffer.concat([encrypted, tag]).toString("base64"),
  };
}

function decryptPayload(payload, passcode) {
  if (!payload || payload.alg !== "AES-256-GCM" || !payload.salt || !payload.iv || !payload.data) {
    throw new Error("Invalid encrypted payload structure.");
  }
  const salt = Buffer.from(payload.salt, "base64");
  const iv = Buffer.from(payload.iv, "base64");
  const combined = Buffer.from(payload.data, "base64");
  if (combined.length < 17) {
    throw new Error("Ciphertext too short.");
  }
  const ciphertext = combined.subarray(0, combined.length - 16);
  const tag = combined.subarray(combined.length - 16);
  const key = deriveKey(passcode, salt, payload.iterations || ITERATIONS);
  const decipher = crypto.createDecipheriv("aes-256-gcm", key, iv);
  decipher.setAuthTag(tag);
  const plain = Buffer.concat([decipher.update(ciphertext), decipher.final()]);
  return JSON.parse(plain.toString("utf8"));
}

function validateGeoData(obj) {
  if (!obj || typeof obj !== "object") {
    throw new Error("Parsed data is not an object.");
  }
  if (!obj.meta || !Array.isArray(obj.meta.cps) || obj.meta.cps.length !== 7) {
    throw new Error("Invalid meta.cps (expected 7 Compulsory Parts).");
  }
  if (!Array.isArray(obj.flashcards) || obj.flashcards.length === 0) {
    throw new Error("Invalid flashcards array.");
  }
}

function parseDataJs(inputPath) {
  const raw = fs.readFileSync(inputPath, "utf8").trim();
  const stripped = raw.replace(/^window\.GEO_DATA\s*=\s*/, "").replace(/;\s*$/, "");
  const obj = JSON.parse(stripped);
  validateGeoData(obj);
  return obj;
}

function summarize(obj) {
  return (
    `CPs=${obj.meta.cps.length}, flashcards=${obj.flashcards.length}, ` +
    `compares=${(obj.compares || []).length}, drills=${(obj.drills || []).length}, ` +
    `traps=${(obj.traps || []).length}, upgrades=${(obj.upgrades || []).length}, ` +
    `workouts=${(obj.workouts || []).length}`
  );
}

const [, , cmd, arg1, arg2] = process.argv;

try {
  if (cmd === "encrypt") {
    if (!arg1) {
      console.error("Usage: node scripts/encrypt_data.mjs encrypt <passcode> [inputJsPath]");
      process.exit(1);
    }
    const inputPath = arg2 ? path.resolve(arg2) : DEFAULT_JS_PATH;
    const obj = parseDataJs(inputPath);
    const payload = encryptJson(obj, arg1);
    fs.writeFileSync(ENC_JSON_PATH, JSON.stringify(payload) + "\n", "utf8");
    console.log(`Encrypted ${path.relative(ROOT, inputPath)} -> ${path.relative(ROOT, ENC_JSON_PATH)} (${summarize(obj)})`);
  } else if (cmd === "rotate") {
    if (!arg1 || !arg2) {
      console.error("Usage: node scripts/encrypt_data.mjs rotate <oldPasscode> <newPasscode>");
      process.exit(1);
    }
    const current = JSON.parse(fs.readFileSync(ENC_JSON_PATH, "utf8"));
    const obj = decryptPayload(current, arg1);
    validateGeoData(obj);
    const nextPayload = encryptJson(obj, arg2);
    fs.writeFileSync(ENC_JSON_PATH, JSON.stringify(nextPayload) + "\n", "utf8");
    console.log(`Rotated passcode in ${path.relative(ROOT, ENC_JSON_PATH)} (${summarize(obj)})`);
  } else if (cmd === "verify") {
    if (!arg1) {
      console.error("Usage: node scripts/encrypt_data.mjs verify <passcode>");
      process.exit(1);
    }
    const current = JSON.parse(fs.readFileSync(ENC_JSON_PATH, "utf8"));
    const obj = decryptPayload(current, arg1);
    validateGeoData(obj);
    console.log(`Verified ${path.relative(ROOT, ENC_JSON_PATH)} OK (${summarize(obj)})`);
  } else {
    console.error("Unknown command. Use: encrypt | rotate | verify");
    process.exit(1);
  }
} catch (err) {
  console.error("Error:", err.message);
  process.exit(1);
}
