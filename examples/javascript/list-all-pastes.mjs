// Print every paste on the account by walking all pages (25 per page, newest first).
// Usage: PASTERLINK_API_KEY=... node list-all-pastes.mjs
const API = process.env.PASTERLINK_API_URL ?? "https://pasterlink.com/api/v1";
const KEY = process.env.PASTERLINK_API_KEY;
if (!KEY) throw new Error("Set PASTERLINK_API_KEY to your API key.");

async function* allPastes() {
  for (let page = 1; ; page++) {
    const response = await fetch(`${API}/pastes?page=${page}`, {
      headers: { Authorization: `Bearer ${KEY}`, Accept: "application/json" },
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const { data, meta } = await response.json();
    yield* data;
    if (meta.current_page >= meta.last_page) return;
  }
}

let count = 0;
for await (const paste of allPastes()) {
  count++;
  // List items have no url field; build it from the slug.
  console.log(`${paste.slug}\t${paste.seen_nbr} views\thttps://pasterlink.com/paste/${paste.slug}\t${paste.title ?? ""}`);
}
console.error(`${count} paste(s)`);
