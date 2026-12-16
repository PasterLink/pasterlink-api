// Permanently delete one of your pastes.
// Usage: PASTERLINK_API_KEY=... node delete-paste.mjs <slug>
const API = process.env.PASTERLINK_API_URL ?? "https://pasterlink.com/api/v1";
const KEY = process.env.PASTERLINK_API_KEY;
if (!KEY) throw new Error("Set PASTERLINK_API_KEY to your API key.");

const slug = process.argv[2];
if (!slug) {
  console.error("Usage: node delete-paste.mjs <slug>");
  process.exit(1);
}
const response = await fetch(`${API}/pastes/${encodeURIComponent(slug)}`, {
  method: "DELETE",
  headers: { Authorization: `Bearer ${KEY}`, Accept: "application/json" },
});
const data = await response.json();
if (!response.ok) {
  console.error(`${response.status} ${data.error?.code}: ${data.error?.message}`);
  process.exit(1);
}
console.log(data.message);
