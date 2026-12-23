// Vercel serverless function: optional AI step. Needs env var ANTHROPIC_API_KEY.
// The page always runs the rules first; this adds an AI second opinion, checked before it is shown.
const LABELS = ["A","B","C","D","E","G","S","O","N"];
const STAGES = ["Before starting","Setup or first instalment","Running for months","Wobble moment","Exit or aftermath","Unclear"];
const SYSTEM = `You label one public post or review about SIP (systematic investment plan) mutual fund investing in India.
Return ONLY JSON: {"label":"A|B|C|D|E|G|S|O|N","stage":"...","reason":"max 20 words","confident":true|false}
Labels (pick ONE main reason): A payment failed or rejected; B wanted to skip, pause, reduce or cancel; C money is tight; D scared by losses; E moving money elsewhere; G does not understand how it works; S support did not help; O about SIPs but no stop-or-continue issue; N not about SIPs.
Stage one of: ${STAGES.join(", ")}.
Rules: describe what the text says. Never recommend any fund, never give investment advice, never tell anyone to buy, sell, continue or stop. If unsure set confident=false.`;
module.exports = async (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ error: "POST only" });
  const key = process.env.ANTHROPIC_API_KEY;
  if (!key) return res.status(501).json({ error: "AI step not configured" });
  let text = "";
  try { text = String((req.body && req.body.text) || "").slice(0, 1500); } catch (e) {}
  if (text.trim().length < 15) return res.status(400).json({ error: "text too short" });
  try {
    const r = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01" },
      body: JSON.stringify({ model: "claude-haiku-5-5", max_tokens: 200, system: SYSTEM, messages: [{ role: "user", content: text }] })
    });
    const j = await r.json();
    const raw = (j.content && j.content[0] && j.content[0].text) || "";
    const out = JSON.parse(raw.slice(raw.indexOf("{"), raw.lastIndexOf("}") + 1));
    // quality gate: reject anything outside the codebook or that reads like advice
    const advice = /\b(you should (buy|sell|invest|stop|continue)|i recommend|buy this fund)\b/i.test(out.reason || "");
    if (!LABELS.includes(out.label) || advice) return res.status(422).json({ error: "failed quality gate" });
    if (!STAGES.includes(out.stage)) out.stage = "Unclear";
    return res.status(200).json({ label: out.label, stage: out.stage, reason: String(out.reason || "").slice(0, 160), confident: out.confident !== false, source: "ai" });
  } catch (e) {
    return res.status(502).json({ error: "AI step failed" });
  }
};
