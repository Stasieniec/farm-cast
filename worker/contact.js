// The contact form. Both deploys use it: wrangler.jsonc (worker/index.js) and scripts/deploy-from-container.mjs.
// Mail goes out through Cloudflare Email Service to the verified addresses in the CONTACT_TO secret
// (comma separated). Nothing is stored.

const LIMITS = { name: 100, email: 200, company: 150, message: 5000 };
const clean = (v, max) => String(v ?? '').replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, ' ').trim().slice(0, max + 1);
const line = (v) => v.replace(/\s+/g, ' ');

/** Returns { values } or { error }. */
export function read(form) {
  const v = Object.fromEntries(Object.keys(LIMITS).map((k) => [k, clean(form.get(k), LIMITS[k])]));
  for (const k of ['name', 'email', 'company']) v[k] = line(v[k]);
  if (Object.keys(LIMITS).some((k) => v[k].length > LIMITS[k])) return { error: 'long' };
  if (!/^[^\s@<>,;:"]+@[^\s@<>,;:"]+\.[^\s@<>,;:".]{2,}$/.test(v.email)) return { error: 'email' };
  if (!v.message) return { error: 'message' };
  return { values: v };
}

export async function contact(request, env) {
  const url = new URL(request.url), wantsJson = (request.headers.get('accept') ?? '').includes('application/json');
  // Without JavaScript the browser lands on one of two small pages; with it, the form shows the answer itself.
  let base = '/';
  const reply = (status, result) => wantsJson
    ? Response.json({ result }, { status, headers: { 'cache-control': 'no-store' } })
    : Response.redirect(new URL(base + (result === 'sent' ? 'sent/' : 'not-sent/'), url).toString(), 303);

  if (request.method !== 'POST') return new Response('Method not allowed', { status: 405, headers: { allow: 'POST' } });
  const origin = request.headers.get('origin');
  if (origin && origin !== url.origin) return reply(403, 'failed');
  if (Number(request.headers.get('content-length') ?? 0) > 60_000) return reply(413, 'long');

  let form;
  try { form = await request.formData(); } catch { return reply(400, 'failed'); }
  if (form.get('lang') === 'pl') base = '/pl/';
  // People never see this field. Bots that fill it in are told it worked.
  if (form.get('website')) return reply(200, 'sent');
  const { values: v, error } = read(form);
  if (error) return reply(400, error);

  const ip = request.headers.get('cf-connecting-ip') ?? 'unknown';
  if (env.CONTACT_LIMIT && !(await env.CONTACT_LIMIT.limit({ key: ip })).success) return reply(429, 'failed');

  try {
    await env.EMAIL.send({
      to: env.CONTACT_TO.split(',').map((x) => x.trim()),
      from: { email: 'form@farm-cast.com', name: 'farm-cast website' },
      replyTo: v.email,
      subject: `Website: ${v.company || v.name || v.email}`,
      text: [v.message, '', `Name: ${v.name || '-'}`, `Email: ${v.email}`, `Company: ${v.company || '-'}`, `Page: ${base === '/pl/' ? 'Polish' : 'English'}`, '', 'Sent from the form on farm-cast.com. Replying goes to them.'].join('\n'),
    });
  } catch (e) {
    console.error('contact form: mail not sent', e.code, e.message);
    return reply(502, 'failed');
  }
  return reply(200, 'sent');
}
