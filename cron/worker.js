// Capital Circuit timer. GitHub's own cron never fires on this repo, so this Cloudflare Worker runs every 5 minutes
// and starts the GitHub Actions workflows. Times are New York time (handles daylight saving):
//   data  (heartbeat.yml):    every 5 min around the clock, every day (since 2026-12-16; was 10); daily wrap 6:15 PM
//   brief (heartbeat-ai.yml): :20 and :50 around the clock from Sunday 7 PM to Friday 6 PM (overnight, pre-market and
//                             market briefs), hourly at :50 on weekends; daily wrap 6:35 PM; nothing else 6-7 PM
//                             (so the evening wrap stays up until the first overnight brief)
// Secret GH_TOKEN (set with `wrangler secret put GH_TOKEN`) = a GitHub token allowed to run this repo's workflows.
const REPO = "capitalcircuit/finance-heartbeat";
const DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

export function nyTime(d) {
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", hourCycle: "h23",
    weekday: "short", hour: "2-digit", minute: "2-digit" }).formatToParts(d).map(x => [x.type, x.value]));
  return { h: +p.hour % 24, m: +p.minute, wd: DAYS.indexOf(p.weekday) };
}

export function plan(d) {
  const { h, m, wd } = nyTime(d), out = [];
  if (h === 18 && m === 15) out.push(["heartbeat.yml", "daily"]);
  else if (m % 5 === 0) out.push(["heartbeat.yml", "hourly"]);
  // trading week = Sunday 7 PM (Asia's Monday) to Friday 6 PM
  const week = (wd >= 1 && wd <= 4) || (wd === 5 && h < 18) || (wd === 0 && h >= 19);
  if (h === 18) { if (m === 35) out.push(["heartbeat-ai.yml", "daily"]); }
  else if (week ? m === 20 || m === 50 : m === 50) out.push(["heartbeat-ai.yml", "hourly"]);
  return out;
}

async function dispatch(env, wf, kind) {
  const r = await fetch(`https://api.github.com/repos/${REPO}/actions/workflows/${wf}/dispatches`, {
    method: "POST",
    headers: { Authorization: `Bearer ${env.GH_TOKEN}`, Accept: "application/vnd.github+json", "User-Agent": "capitalcircuit-timer",
      "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json" },
    body: JSON.stringify({ ref: "main", inputs: { kind } }),
  });
  return `${wf} ${kind}: ${r.status}${r.ok ? "" : " " + (await r.text()).slice(0, 200)}`;
}

export default {
  async scheduled(event, env, ctx) {
    const d = new Date(event.scheduledTime);
    d.setUTCSeconds(0, 0);
    d.setUTCMinutes(Math.round(d.getUTCMinutes() / 5) * 5);  // the trigger can fire a few seconds late
    const jobs = plan(d);
    if (!jobs.length) return;
    const res = await Promise.all(jobs.map(([wf, kind]) => dispatch(env, wf, kind)));
    console.log(d.toISOString(), res.join(" | "));
  },
  async fetch() {
    return new Response("Capital Circuit timer: starts the data run every 5 min around the clock and the brief every 30 min (hourly on weekends).\n",
      { headers: { "content-type": "text/plain" } });
  },
};
