// Check that an API key works and show the account's Creator Mode status.
// Usage: PASTERLINK_API_KEY=... node verify-key.mjs   (Node.js 18+)
const API = process.env.PASTERLINK_API_URL ?? "https://pasterlink.com/api/v1";
const KEY = process.env.PASTERLINK_API_KEY;
if (!KEY) throw new Error("Set PASTERLINK_API_KEY to your API key.");

const response = await fetch(`${API}/profile`, {
  headers: { Authorization: `Bearer ${KEY}`, Accept: "application/json" },
});

if (response.status === 401) {
  console.error("The API key is missing, invalid, revoked or expired.");
  process.exit(1);
}
if (response.status === 403) {
  const { error } = await response.json();
  console.error(`Access refused: ${error.message}`);
  process.exit(1);
}
if (!response.ok) throw new Error(`HTTP ${response.status}`);

const profile = await response.json();
console.log(`Key OK for account #${profile.id} (${profile.name})`);
console.log(`API version: ${response.headers.get("x-api-version")}`);
console.log(`Creator Mode: ${profile.is_creator ? "unlocked" : "locked"}`);
console.log(`Total paste views: ${profile.total_paste_views} (unlock threshold ${profile.creator_unlock_threshold})`);
console.log(`Rate limit remaining this minute: ${response.headers.get("x-ratelimit-remaining")}`);
