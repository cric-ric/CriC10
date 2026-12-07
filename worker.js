import { EmailMessage } from "cloudflare:email";
const APPS = { "3dplop": "3DPlop!", "3dcarsim": "3D CarSim", "audioinvestigator": "AudioInvestigator", "lapinvestigator": "LapInvestigator", "mycairn": "MyCairn" };
const clean = (s, n) => String(s || "").replace(/[\r\n\t]+/g, " ").trim().slice(0, n);
const b64 = (s) => btoa(String.fromCharCode(...new TextEncoder().encode(s)));
const json = (status, ok) => new Response(JSON.stringify({ ok }), { status, headers: { "content-type": "application/json" } });
async function contact(req, env) {
  if (req.method !== "POST") return json(405, false);
  let f; try { f = await req.formData(); } catch { return json(400, false); }
  if (f.get("website")) return json(200, true); // honeypot: bots fill it
  const t = Number(f.get("t") || 0); if (!t || Date.now() - t < 3000) return json(400, false); // sent too fast
  const app = clean(f.get("app"), 40), email = clean(f.get("email"), 200), name = clean(f.get("name"), 100), lang = clean(f.get("lang"), 2);
  const msg = String(f.get("message") || "").trim().slice(0, 5000);
  if (!APPS[app] || !/^[^\s@<>",;]+@[^\s@<>",;]+\.[^\s@<>",;]+$/.test(email) || msg.length < 2) return json(400, false);
  const subj = `[${APPS[app]}] ${name || email}: ${clean(msg, 60)}`;
  const body = `App: ${APPS[app]}\nFrom: ${name} <${email}>\nLanguage: ${lang}\nIP country: ${req.cf?.country || "?"}\n\n${msg}\n`;
  const raw = [
    `From: "${APPS[app]} contact form" <contact@cric-10.com>`, `To: <${env.TO}>`, `Reply-To: <${email}>`,
    `Subject: =?UTF-8?B?${b64(subj)}?=`, `Message-ID: <${crypto.randomUUID()}@cric-10.com>`, `Date: ${new Date().toUTCString()}`,
    `X-CriC10-App: ${app}`, "MIME-Version: 1.0", 'Content-Type: text/plain; charset="UTF-8"', "Content-Transfer-Encoding: base64", "",
    b64(body).replace(/.{76}/g, "$&\r\n"), ""].join("\r\n");
  try { await env.MAIL.send(new EmailMessage("contact@cric-10.com", env.TO, raw)); } catch (e) { console.log("send failed", e); return json(500, false); }
  return json(200, true);
}
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === "/api/contact") return contact(req, env);
    return env.ASSETS.fetch(req);
  },
};
