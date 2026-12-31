# Meta Pixel + Conversions API — community.theviralcircle.io

Two parts. **Do Part A first and verify it**, then Part B. Part B depends
on the `_fbp` cookie, which only exists once the base pixel has run.

The pixel **event code already exists** in the build and works correctly
(events queue until `fbq` is defined, then drain; standard events already
carry an `eventID`). **Do not change any existing `fbq(...)` call or
tracking helper.** They are correct — they were just never powered.

The pixel ID below (`1008513208475779`) is the live one. No placeholders
are left to swap.

---

# PART A — Browser pixel

## A1. `index.html` — add to `<head>`, as high as possible

```html
<!-- Meta Pixel -->
<script>
!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;
n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,
document,'script','https://connect.facebook.net/en_US/fbevents.js');
fbq('init', '1008513208475779');
fbq('track', 'PageView');
</script>
<noscript><img height="1" width="1" style="display:none"
src="https://www.facebook.com/tr?id=1008513208475779&ev=PageView&noscript=1"/></noscript>
<!-- End Meta Pixel -->
```

## A2. `tvc-creator-community-thank-you-ghl_2.html` — same block in `<head>`

This file is served directly, outside the React app, so it does **not**
inherit the pixel from `index.html`. It needs its own copy.

## A3. SPA PageView on route change

The base snippet fires one PageView on load; client-side navigations fire
nothing further. Inside the router, where `useLocation` is available:

```jsx
const location = useLocation();
useEffect(() => {
  if (typeof window.fbq === 'function') window.fbq('track', 'PageView');
}, [location.pathname]);
```

## A4. Verify before starting Part B

Events Manager → **Test Events**. Walk the funnel and confirm:

| Where | Event | Must have |
|---|---|---|
| Landing CTA | `TVC_CTAClick` | — |
| Assessment step 3 | **`Lead`** | **Event ID** |
| Result screen | `TVC_QualifiedLead` / `TVC_GrowthLead` | — |
| Thank you | **`Schedule`** | **Event ID** |

Also confirm a `_fbp` cookie now exists in the browser. Part B needs it.

---

# PART B — Conversions API (Vercel)

Server-side copies of `Lead` and `Schedule`, deduplicated against the
browser events by `event_id`. Only those two — the custom `TVC_*` events
stay browser-only.

## B1. Vercel environment variables

Project → Settings → Environment Variables (all environments):

| Name | Value |
|---|---|
| `META_PIXEL_ID` | the pixel ID |
| `META_CAPI_TOKEN` | Events Manager → Settings → Conversions API → Generate access token |
| `META_API_VERSION` | current Graph API version, e.g. `v21.0` — confirm in Events Manager |
| `META_TEST_EVENT_CODE` | the Test Events code, **while testing only — remove before launch** |

**The token is a server secret and is deliberately not written in this
document.** Generate it in Events Manager and paste it straight into
Vercel's environment variables. It must never appear in client code, in
the repo, in chat, or in any `VITE_`/`NEXT_PUBLIC_` prefixed variable.

## B2. `api/capi.js`

```js
import crypto from 'crypto';

const sha256 = (v) => crypto.createHash('sha256').update(v).digest('hex');
const normLower = (v) => String(v).trim().toLowerCase();
const normPhone = (v) => String(v).replace(/[^0-9]/g, '');

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'method_not_allowed' });

  const PIXEL = process.env.META_PIXEL_ID;
  const TOKEN = process.env.META_CAPI_TOKEN;
  if (!PIXEL || !TOKEN) return res.status(500).json({ error: 'not_configured' });

  const b = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});

  // Only these two are mirrored server-side.
  const ALLOWED = ['Lead', 'Schedule'];
  if (!ALLOWED.includes(b.event_name)) return res.status(400).json({ error: 'event_not_allowed' });
  if (!b.event_id) return res.status(400).json({ error: 'event_id_required' });

  const ip = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim();
  const ua = req.headers['user-agent'] || '';

  // Hashed fields must be normalised before hashing. IP and UA are NOT hashed.
  const user_data = {};
  if (ip) user_data.client_ip_address = ip;
  if (ua) user_data.client_user_agent = ua;
  if (b.email)      user_data.em = [sha256(normLower(b.email))];
  if (b.phone)      user_data.ph = [sha256(normPhone(b.phone))];
  if (b.first_name) user_data.fn = [sha256(normLower(b.first_name))];
  if (b.last_name)  user_data.ln = [sha256(normLower(b.last_name))];
  if (b.fbp) user_data.fbp = b.fbp;
  if (b.fbc) user_data.fbc = b.fbc;

  const payload = {
    data: [{
      event_name: b.event_name,
      event_time: Math.floor(Date.now() / 1000),
      event_id: b.event_id,                 // must equal the browser eventID
      action_source: 'website',
      event_source_url: b.event_source_url,
      user_data,
      custom_data: b.custom_data || {},
    }],
  };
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

Never return the Meta error body to the browser — it can echo the token.

## B3. Front-end helper

```js
const cookie = (n) =>
  document.cookie.match('(^|;)\\s*' + n + '\\s*=\\s*([^;]+)')?.pop() || '';

export function sendCapi(eventName, eventId, data = {}) {
  if (!eventId) return;                       // no id, no dedup — don't send
  try {
    // _fbc only exists if the visitor arrived with fbclid; build it if missing.
    let fbc = cookie('_fbc');
    if (!fbc) {
      const id = new URLSearchParams(window.location.search).get('fbclid');
      if (id) fbc = `fb.1.${Date.now()}.${id}`;
    }
    fetch('/api/capi', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      keepalive: true,
      body: JSON.stringify({
        event_name: eventName,
        event_id: eventId,
        event_source_url: window.location.href.split('#')[0],
        fbp: cookie('_fbp'),
        fbc,
        ...data,
      }),
    }).catch(() => {});
  } catch {}
}
```

## B4. Wire it to the two events

Call `sendCapi` alongside the existing `fbq` calls, passing **the same
event ID the pixel already uses** — the assessment builds these as
`lead_event_id` and `qualified_event_id`.

- **Assessment, step 3** — where `Lead` fires:
  `sendCapi('Lead', <the same eventID>, { email, phone, first_name, last_name })`
- **Thank-you page** — where `Schedule` fires. This page is plain HTML,
  so inline the same logic there rather than importing the helper.

Send whatever identity fields the page already holds. More matched fields
means better match quality; never invent or guess values.

## B5. Verify

1. Events Manager → Test Events with `META_TEST_EVENT_CODE` set.
2. Walk the funnel. Each of `Lead` and `Schedule` should appear **once**,
   marked as received from both **Browser** and **Server**.
3. Confirm the pair shows as **Deduplicated**. Two separate rows for the
   same action means the `event_id` values do not match — fix that before
   launch, or every conversion is counted twice.
4. **Remove `META_TEST_EVENT_CODE`** and redeploy.

---

## Do not

- Change any existing `fbq(...)` call or tracking helper.
- Add a second `fbq('init', ...)` anywhere, or install via a tag manager
  on top of this — one install only.
- Put `META_CAPI_TOKEN` in client code, in the repo, or in any variable
  exposed to the browser.
- Mirror the `TVC_*` custom events server-side. Browser-only is correct
  for those.
