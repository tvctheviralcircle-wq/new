# Addendum — CRM events through `api/capi.js`

Read **after** `HAMZA-pixel-install.md`. This replaces the handler in
Part B section B2; everything else in that document still stands.

## What changes and why

The original handler accepted `Lead` and `Schedule` from the browser only.
GHL now needs to post two more events server-to-server when a deal
progresses in the CRM:

| Event | Fired by | Carries |
|---|---|---|
| `TVC_QualifiedCall` | GHL, when a booked call is marked Showed | — |
| `Purchase` | GHL, when an opportunity is marked Won | deal value |

Those two **must be authenticated**. An open endpoint that accepts
`Purchase` lets anyone inject fake revenue, and Meta will then optimise
toward whatever looks like it bought — worse than a fake lead.

Browser events stay unauthenticated, because a browser cannot hold a
secret, and remain restricted to the two names that carry no value.

## New environment variable

| Name | Value |
|---|---|
| `TVC_CAPI_KEY` | a long random string, e.g. `openssl rand -hex 32` |

Same string goes in the GHL webhook header. Server-side only — never in
client code, and not in this repo.

---

## Replacement `api/capi.js`

```js
import crypto from 'crypto';

const sha256 = (v) => crypto.createHash('sha256').update(v).digest('hex');
const lower  = (v) => String(v).trim().toLowerCase();
const digits = (v) => String(v).replace(/[^0-9]/g, '');

// GHL sends an UNRESOLVED merge token as the literal string
// "{{contact.fbp}}" when the field is empty. Anything with braces is absent.
const clean = (v) => {
  const s = String(v ?? '').trim();
  if (!s || s.includes('{{') || s.includes('}}')) return '';
  return s;
};

const BROWSER_EVENTS = new Set(['Lead', 'Schedule']);
const SERVER_EVENTS  = new Set(['Purchase', 'TVC_QualifiedCall']);

function keyOk(given) {
  const want = process.env.TVC_CAPI_KEY || '';
  if (!want) return false;
  const a = Buffer.from(String(given || ''));
  const b = Buffer.from(want);
  if (a.length !== b.length) return false;       // timingSafeEqual throws otherwise
  return crypto.timingSafeEqual(a, b);
}

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'method_not_allowed' });

  const PIXEL = process.env.META_PIXEL_ID;
  const TOKEN = process.env.META_CAPI_TOKEN;
  if (!PIXEL || !TOKEN) return res.status(500).json({ error: 'not_configured' });

  const b = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});
  const name = clean(b.event_name);

  const isServer  = SERVER_EVENTS.has(name);
  const isBrowser = BROWSER_EVENTS.has(name);
  if (!isServer && !isBrowser) return res.status(400).json({ error: 'event_not_allowed' });

  if (isServer && !keyOk(req.headers['x-tvc-key'])) {
    return res.status(401).json({ error: 'unauthorized' });
  }

  const eventId = clean(b.event_id);
  if (!eventId) return res.status(400).json({ error: 'event_id_required' });

  const user_data = {};

  // Browser events: the IP and UA belong to the visitor, so they help matching.
  // Server events: they would be GHL's, which actively hurts matching. Omit.
  if (isBrowser) {
    const ip = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim();
    const ua = req.headers['user-agent'] || '';
    if (ip) user_data.client_ip_address = ip;
    if (ua) user_data.client_user_agent = ua;
  }

  const em = clean(b.email), ph = clean(b.phone);
  const fn = clean(b.first_name), ln = clean(b.last_name);
  const fbp = clean(b.fbp), fbc = clean(b.fbc);
  if (em)  user_data.em = [sha256(lower(em))];
  if (ph)  user_data.ph = [sha256(digits(ph))];
  if (fn)  user_data.fn = [sha256(lower(fn))];
  if (ln)  user_data.ln = [sha256(lower(ln))];
  if (fbp) user_data.fbp = fbp;
  if (fbc) user_data.fbc = fbc;

  // IP and user agent alone are not enough: Meta accepts such an event but
  // will almost never match it. Require something that identifies a person.
  if (!em && !ph && !fn && !ln && !fbp && !fbc) {
    return res.status(400).json({ error: 'no_user_data' });
  }

  const custom_data = { ...(b.custom_data || {}) };
  if (name === 'Purchase') {
    // GHL may send "$5,000" or "5000.00".
    const v = Number(String(custom_data.value ?? '').replace(/[^0-9.]/g, ''));
    if (!Number.isFinite(v) || v <= 0) return res.status(400).json({ error: 'purchase_value_required' });
    custom_data.value = v;
    custom_data.currency = clean(custom_data.currency) || 'USD';
  }

  const event = {
    event_name: name,
    event_time: Math.floor(Date.now() / 1000),
    event_id: eventId,
    action_source: isBrowser ? 'website' : 'other',
    user_data,
    custom_data,
  };
  const url = clean(b.event_source_url);
  if (url) event.event_source_url = url;

  const payload = { data: [event] };
  if (process.env.META_TEST_EVENT_CODE) payload.test_event_code = process.env.META_TEST_EVENT_CODE;

  try {
    const v = process.env.META_API_VERSION || 'v21.0';
    const r = await fetch(
      `https://graph.facebook.com/${v}/${PIXEL}/events?access_token=${encodeURIComponent(TOKEN)}`,
      { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) }
    );
    const j = await r.json();
    if (!r.ok) {
      console.error('CAPI rejected:', JSON.stringify(j));
      return res.status(502).json({ error: 'capi_rejected' });
    }
    return res.status(200).json({ ok: true, events_received: j.events_received });
  } catch (e) {
    console.error('CAPI failed:', e);
    return res.status(502).json({ error: 'capi_failed' });
  }
}
```

---

## Three decisions worth knowing about

**`action_source` differs.** Browser events are `website`. CRM events are
`other`, because the conversion did not happen on the site — a deal closes
on a call. Sending `website` for those misreports where conversions occur.

**IP and user agent are dropped on server events.** They would be GHL's
data centre, not the customer. Sending them lowers match quality rather
than raising it.

**Unresolved merge tokens are stripped.** When a GHL field is empty the
webhook can send the literal text `{{contact.fbp}}`. Passed through, that
becomes a garbage identifier Meta tries to match on. `clean()` drops
anything containing braces.

---

## Test

`Lead` and `Schedule` are unchanged — retest them as Part B describes.

For the two new ones, with `META_TEST_EVENT_CODE` set:

```bash
# should return 401
curl -i -X POST https://community.theviralcircle.io/api/capi \
  -H 'Content-Type: application/json' \
  -d '{"event_name":"Purchase","event_id":"t1","email":"a@b.com",
       "custom_data":{"value":"1000","currency":"USD"}}'

# should return 200 and appear in Test Events
curl -i -X POST https://community.theviralcircle.io/api/capi \
  -H 'Content-Type: application/json' \
  -H 'X-TVC-Key: THE_KEY' \
  -d '{"event_name":"Purchase","event_id":"t2","email":"a@b.com",
       "custom_data":{"value":"$1,000","currency":"USD"}}'
```

The second should show **Purchase, value 1000** — proving the currency
symbol and comma were parsed. Remove `META_TEST_EVENT_CODE` when done.
