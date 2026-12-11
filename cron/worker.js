// Capital Circuit timer. GitHub's own cron never fires on this repo, so this Cloudflare Worker runs every 5 minutes
// and starts the GitHub Actions workflows on the intended schedule (times in UTC):
//   data  (heartbeat.yml):    every 10 min Mon-Fri 13:05-21:55, hourly at :35 otherwise, daily wrap 23:15
//   brief (heartbeat-ai.yml): :20 and :50 Mon-Fri 13-21, daily wrap 23:35
// Secret GH_TOKEN (set with `wrangler secret put GH_TOKEN`) = a GitHub token allowed to run this repo's workflows.
const REPO = "capitalcircuit/finance-heartbeat";

export function plan(d) {
  const h = d.getUTCHours(), m = d.getUTCMinutes(), wd = d.getUTCDay(), weekday = wd >= 1 && wd <= 5, market = weekday && h >= 13 && h <= 21;
  const out = [];
  if (h === 23 && m === 15) out.push(["heartbeat.yml", "daily"]);
  else if (market ? m % 10 === 5 : m === 35 && h !== 23) out.push(["heartbeat.yml", "hourly"]);
  if (h === 23 && m === 35) out.push(["heartbeat-ai.yml", "daily"]);
  else if (market && (m === 20 || m === 50)) out.push(["heartbeat-ai.yml", "hourly"]);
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
    return new Response("Capital Circuit timer: starts the data run every 10 min in market hours (hourly otherwise) and the brief every 30 min.\n",
      { headers: { "content-type": "text/plain" } });
  },
};
