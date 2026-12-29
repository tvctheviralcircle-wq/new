# Webhook update — assessment + next-steps

Two string constants need changing. Nothing else.

Do **not** copy the HTML files from `tvc-creator-community/ghl-export/funnel-v2/` —
those are the pre-React exports and still carry the old absolute URLs you already
replaced with relative routes. Only the webhook line below has changed.

---

## 1. Assessment component  (route `/creator-community-booking`)

Constant name in the original source: `LEAD_WEBHOOK_URL`

**Find:**
```
https://services.leadconnectorhq.com/hooks/U6iljIZCcQuUJGSNypWA/webhook-trigger/85c19506-823f-494d-bb13-7dabfba9c5ec
```

**Replace with:**
```
https://services.leadconnectorhq.com/hooks/U6iljIZCcQuUJGSNypWA/webhook-trigger/8ed07661-3c18-4039-bfc9-f9878d9bc6cf
```

---

## 2. Next-steps component  (route `/creator-community-next-steps`)

Constant name in the original source: `LEAD_WEBHOOK_URL`

**Find:** the same `85c19506-823f-494d-bb13-7dabfba9c5ec` URL

**Replace with:**
```
https://services.leadconnectorhq.com/hooks/U6iljIZCcQuUJGSNypWA/webhook-trigger/cf7c87c9-bd7d-4719-84dc-b14f0f024165
```

---

## Important

The two URLs are **different**:

| Page | Webhook ends in |
|------|-----------------|
| assessment     | `8ed07661-…-f9878d9bc6cf` |
| next-steps     | `cf7c87c9-…-b14f0f024165` |

Swapped, disqualified visitors enter the qualified-lead flow and nothing errors
anywhere. Please double-check which URL went into which file before deploying.

After deploy, confirm no `85c19506` remains:

```bash
curl -s https://community.theviralcircle.io/ \
| grep -o '/assets/index-[A-Za-z0-9_-]*\.js' | head -1
```

Fetch that bundle and the two chunks it references, then grep for `85c19506`.
Expected: zero matches, and `8ed07661` / `cf7c87c9` present once each.

> Note: the next-steps webhook was reissued on 2026-12-29. If you saw an
> earlier version of this note with a URL ending `c953aaa51713`, that one is
> dead — GHL retires the old URL when a trigger is recreated. Use the
> `cf7c87c9-…` URL above.

Reference commit: `0d0cd94` on branch `claude/whop-website-changes-8hokj1`
