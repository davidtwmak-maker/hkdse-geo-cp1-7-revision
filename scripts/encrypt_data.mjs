#!/usr/bin/env node
/**
 * AES-256-GCM + PBKDF2-SHA256 data packager for HKDSE Geography Revision Hub.
 *
 * Usage:
 *   node scripts/encrypt_data.mjs encrypt    "<passcode>" [inputJsPath]
 *   node scripts/encrypt_data.mjs encrypt-mc "<passcode>" [inputJsonPath]
 *   node scripts/encrypt_data.mjs rotate     "<old_passcode>" "<new_passcode>"
 *   node scripts/encrypt_data.mjs verify     "<passcode>"
 */

import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const DEFAULT_JS_PATH = path.join(ROOT, "data.js");
const ENC_JSON_PATH = path.join(ROOT, "data.enc.json");
const MC_ENC_JSON_PATH = path.join(ROOT, "mc", "mc.enc.json");
const ITERATIONS = 210000;

const norm = (pw) => String(pw || "").trim().toLowerCase();

function deriveKey(passcode, salt, iterations = ITERATIONS) {
  const normalized = norm(passcode);
  if (!normalized) {
    throw new Error("Passcode cannot be empty.");
  }
  return crypto.pbkdf2Sync(Buffer.from(normalized, "utf8"), salt, iterations, 32, "sha256");
}

function encryptJson(jsonObj, passcode, explicitSaltBuf = null, iterations = ITERATIONS) {
  const salt = explicitSaltBuf || crypto.randomBytes(16);
  const iv = crypto.randomBytes(12);
  const key = deriveKey(passcode, salt, iterations);
  const cipher = crypto.createCipheriv("aes-256-gcm", key, iv);
  const plaintext = Buffer.from(JSON.stringify(jsonObj), "utf8");
  const encrypted = Buffer.concat([cipher.update(plaintext), cipher.final()]);
  const tag = cipher.getAuthTag();
  return {
    v: 1,
    alg: "AES-256-GCM",
    kdf: "PBKDF2-SHA256",
    iterations,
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
  if (!obj.meta || !Array.isArray(obj.meta.cps) || obj.meta.cps.length < 7) {
    throw new Error("Invalid meta.cps (expected at least 7 syllabus parts).");
  }
  if (!Array.isArray(obj.flashcards) || obj.flashcards.length === 0) {
    throw new Error("Invalid flashcards array.");
  }
}

function validateMcData(obj) {
  if (!obj || typeof obj !== "object") {
    throw new Error("Parsed MC data is not an object.");
  }
  if (!Array.isArray(obj.questions) || obj.questions.length === 0) {
    throw new Error("Invalid MC questions array.");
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

function summarizeMc(obj) {
  const official = obj.questions.filter((q) => q.official).length;
  return `total=${obj.questions.length}, official=${official}, practice=${obj.questions.length - official}`;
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
  } else if (cmd === "encrypt-mc") {
    if (!arg1 || !arg2) {
      console.error("Usage: node scripts/encrypt_data.mjs encrypt-mc <passcode> <inputJsonPath>");
      process.exit(1);
    }
    const dataPayload = JSON.parse(fs.readFileSync(ENC_JSON_PATH, "utf8"));
    const dataObj = decryptPayload(dataPayload, arg1);
    validateGeoData(dataObj);

    const inputPath = path.resolve(arg2);
    const mcObj = JSON.parse(fs.readFileSync(inputPath, "utf8"));
    validateMcData(mcObj);

    const sharedSalt = Buffer.from(dataPayload.salt, "base64");
    const iterations = dataPayload.iterations || ITERATIONS;
    const mcPayload = encryptJson(mcObj, arg1, sharedSalt, iterations);
    fs.mkdirSync(path.dirname(MC_ENC_JSON_PATH), { recursive: true });
    fs.writeFileSync(MC_ENC_JSON_PATH, JSON.stringify(mcPayload) + "\n", "utf8");
    console.log(`Encrypted ${inputPath} -> ${path.relative(ROOT, MC_ENC_JSON_PATH)} (${summarizeMc(mcObj)}, shared salt OK)`);
  } else if (cmd === "rotate") {
    if (!arg1 || !arg2) {
      console.error("Usage: node scripts/encrypt_data.mjs rotate <oldPasscode> <newPasscode>");
      process.exit(1);
    }
    const current = JSON.parse(fs.readFileSync(ENC_JSON_PATH, "utf8"));
    const obj = decryptPayload(current, arg1);
    validateGeoData(obj);

    let mcObj = null;
    if (fs.existsSync(MC_ENC_JSON_PATH)) {
      const currentMc = JSON.parse(fs.readFileSync(MC_ENC_JSON_PATH, "utf8"));
      mcObj = decryptPayload(currentMc, arg1);
      validateMcData(mcObj);
    }

    const newSalt = crypto.randomBytes(16);
    const nextPayload = encryptJson(obj, arg2, newSalt, ITERATIONS);
    fs.writeFileSync(ENC_JSON_PATH, JSON.stringify(nextPayload) + "\n", "utf8");
    console.log(`Rotated passcode in ${path.relative(ROOT, ENC_JSON_PATH)} (${summarize(obj)})`);

    if (mcObj) {
      const nextMcPayload = encryptJson(mcObj, arg2, newSalt, ITERATIONS);
      fs.writeFileSync(MC_ENC_JSON_PATH, JSON.stringify(nextMcPayload) + "\n", "utf8");
      console.log(`Rotated passcode in ${path.relative(ROOT, MC_ENC_JSON_PATH)} (${summarizeMc(mcObj)})`);
    }
  } else if (cmd === "verify") {
    if (!arg1) {
      console.error("Usage: node scripts/encrypt_data.mjs verify <passcode>");
      process.exit(1);
    }
    const current = JSON.parse(fs.readFileSync(ENC_JSON_PATH, "utf8"));
    const obj = decryptPayload(current, arg1);
    validateGeoData(obj);
    console.log(`Verified ${path.relative(ROOT, ENC_JSON_PATH)} OK (${summarize(obj)})`);

    if (fs.existsSync(MC_ENC_JSON_PATH)) {
      const currentMc = JSON.parse(fs.readFileSync(MC_ENC_JSON_PATH, "utf8"));
      if (currentMc.salt !== current.salt) {
        throw new Error("Salt mismatch between data.enc.json and mc/mc.enc.json!");
      }
      const mcObj = decryptPayload(currentMc, arg1);
      validateMcData(mcObj);
      console.log(`Verified ${path.relative(ROOT, MC_ENC_JSON_PATH)} OK (${summarizeMc(mcObj)}, salt matches)`);
    }
  } else {
    console.error("Unknown command. Use: encrypt | encrypt-mc | rotate | verify");
    process.exit(1);
  }
} catch (err) {
  console.error("Error:", err.message);
  process.exit(1);
}
