// Update a paste's title; pass --remove-password to remove its password.
// Usage: PASTERLINK_API_KEY=... node update-paste.mjs <slug> "New title" [--remove-password]
const API = process.env.PASTERLINK_API_URL ?? "https://pasterlink.com/api/v1";
const KEY = process.env.PASTERLINK_API_KEY;
if (!KEY) throw new Error("Set PASTERLINK_API_KEY to your API key.");

const [slug, title, flag] = process.argv.slice(2);
if (!slug || !title) {
  console.error('Usage: node update-paste.mjs <slug> "New title" [--remove-password]');
  process.exit(1);
}
const changes = { title };
if (flag === "--remove-password") changes.password = null; // null removes the password

const response = await fetch(`${API}/pastes/${encodeURIComponent(slug)}`, {
  method: "PATCH",
  headers: { Authorization: `Bearer ${KEY}`, Accept: "application/json", "Content-Type": "application/json" },
  body: JSON.stringify(changes),
});
const data = await response.json();
if (!response.ok) {
  console.error(`${response.status} ${data.error?.code}: ${data.error?.message}`);
  process.exit(1);
}
console.log(`Updated ${data.url} (title: ${JSON.stringify(data.title)}, password protected: ${data.password_protected})`);
