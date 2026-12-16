// Print a short analytics report for all your pastes.
// Usage: PASTERLINK_API_KEY=... node analytics-report.mjs [7days|30days|6months]
const API = process.env.PASTERLINK_API_URL ?? "https://pasterlink.com/api/v1";
const KEY = process.env.PASTERLINK_API_KEY;
if (!KEY) throw new Error("Set PASTERLINK_API_KEY to your API key.");
const period = process.argv[2] ?? "7days";

const response = await fetch(`${API}/analytics?period=${encodeURIComponent(period)}`, {
  headers: { Authorization: `Bearer ${KEY}`, Accept: "application/json" },
});
if (!response.ok) throw new Error(`HTTP ${response.status}`);
const data = await response.json();

console.log(`Period ${data.period}: ${data.dateRange.start} to ${data.dateRange.end}`);
console.log(`Views: ${data.totals.views}  Unique visitors: ${data.totals.unique_visitors}`);
for (const [title, rows, label] of [
  ["Top countries", data.countries, "country"],
  ["Devices", data.devices, "device"],
  ["Top referrers", data.referrers, "referrer"],
]) {
  console.log(`\n${title}:`);
  if (rows.length === 0) console.log("  (none yet)");
  for (const row of rows.slice(0, 5)) console.log(`  ${String(row[label]).padEnd(30)} ${row.views}`);
}
