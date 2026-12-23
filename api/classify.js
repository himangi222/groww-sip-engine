// Vercel serverless function: optional AI second opinion using Google Gemini (free tier key from Google AI Studio).
// Needs env var GEMINI_API_KEY. Optional: GEMINI_MODEL (default gemini-3.5-flash-lite).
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
  const key = process.env.GEMINI_API_KEY;
  if (!key) return res.status(501).json({ error: "AI step not configured" });
  const model = process.env.GEMINI_MODEL || "gemini-3.5-flash-lite";
  let text = "";
  try { text = String((req.body && req.body.text) || "").slice(0, 1500); } catch (e) {}
  if (text.trim().length < 15) return res.status(400).json({ error: "text too short" });
  try {
    const r = await fetch("https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent", {
      method: "POST",
      headers: { "content-type": "application/json", "x-goog-api-key": key },
      body: JSON.stringify({
        systemInstruction: { parts: [{ text: SYSTEM }] },
        contents: [{ role: "user", parts: [{ text }] }],
        generationConfig: { responseMimeType: "application/json", temperature: 0, maxOutputTokens: 300 }
      })
    });
    const j = await r.json();
    if (!r.ok) return res.status(502).json({ error: "Gemini rejected the request", detail: String((j.error && j.error.message) || r.status).slice(0, 200) });
    const raw = (j.candidates && j.candidates[0] && j.candidates[0].content && j.candidates[0].content.parts && j.candidates[0].content.parts[0] && j.candidates[0].content.parts[0].text) || "";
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
