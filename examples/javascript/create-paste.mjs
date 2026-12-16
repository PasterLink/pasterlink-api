// Create a paste safely: retry on rate limits and network errors without duplicates.
// The same Idempotency-Key is sent on every attempt, so a retry within 60 s returns
// the original response instead of creating a second paste.
// Usage: PASTERLINK_API_KEY=... node create-paste.mjs "Paste body" ["Optional title"]
import { randomUUID } from "node:crypto";
import { setTimeout as sleep } from "node:timers/promises";
import { pathToFileURL } from "node:url";

const API = process.env.PASTERLINK_API_URL ?? "https://pasterlink.com/api/v1";
const KEY = process.env.PASTERLINK_API_KEY;
if (!KEY) throw new Error("Set PASTERLINK_API_KEY to your API key.");
const MAX_ATTEMPTS = 5;
const MAX_WAIT_SECONDS = 120;

export async function createPaste(body, title) {
  const payload = title ? { body, title } : { body };
  const headers = {
    Authorization: `Bearer ${KEY}`,
    Accept: "application/json",
    "Content-Type": "application/json",
    "Idempotency-Key": randomUUID(),
  };

  for (let attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
    let response;
    try {
      response = await fetch(`${API}/pastes`, { method: "POST", headers, body: JSON.stringify(payload) });
    } catch (networkError) {
      if (attempt === MAX_ATTEMPTS) throw networkError;
      await sleep(2 ** attempt * 1000);
      continue;
    }

    if (response.status === 429) {
      const wait = Number(response.headers.get("retry-after") ?? 2 ** attempt);
      if (attempt === MAX_ATTEMPTS || wait > MAX_WAIT_SECONDS) throw new Error("Rate limited; try again later.");
      console.error(`Rate limited, waiting ${wait}s...`);
      await sleep(wait * 1000);
      continue;
    }

    const data = await response.json();
    if (!response.ok) {
      const { code, message, details = {} } = data.error ?? {};
      const fields = Object.entries(details).map(([field, msgs]) => `${field}: ${msgs.join(" ")}`).join("; ");
      throw new Error(`${response.status} ${code}: ${message} ${fields}`.trim());
    }
    return data;
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [body, title] = process.argv.slice(2);
  if (!body) {
    console.error('Usage: node create-paste.mjs "Paste body" ["Optional title"]');
    process.exit(1);
  }
  const paste = await createPaste(body, title);
  console.log(paste.url);
}
