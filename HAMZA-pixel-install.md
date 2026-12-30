# Meta Pixel install — community.theviralcircle.io

The pixel **event code already exists** in the build and works correctly
(queue + retry + eventID). The only thing missing is the base pixel that
defines `window.fbq`. Once it loads, the queued events drain automatically.

**No event code needs to change. Do not touch the tracking helpers.**

Replace `PIXEL_ID_HERE` with the real ID in all four places below.

---

## 1. `index.html` — add to `<head>`, as high as possible

```html
<!-- Meta Pixel -->
<script>
!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;
n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,
document,'script','https://connect.facebook.net/en_US/fbevents.js');
fbq('init', 'PIXEL_ID_HERE');
fbq('track', 'PageView');
</script>
<noscript><img height="1" width="1" style="display:none"
src="https://www.facebook.com/tr?id=PIXEL_ID_HERE&ev=PageView&noscript=1"/></noscript>
<!-- End Meta Pixel -->
```

## 2. `tvc-creator-community-thank-you-ghl_2.html` — same block in `<head>`

This file is served directly, outside the React app, so it does **not**
inherit the pixel from `index.html`. It needs its own copy.

It already fires `Schedule` with an eventID — that will start working as
soon as the base pixel is present.

## 3. SPA PageView on route change

The base snippet fires one PageView on initial load. Because this is a
single-page app, client-side navigations fire nothing further. Add this
inside the router (wherever `useLocation` is available):

```jsx
const location = useLocation();
useEffect(() => {
  if (typeof window.fbq === 'function') {
    window.fbq('track', 'PageView');
  }
}, [location.pathname]);
```

Skip the initial render if you want to avoid a double PageView on load;
a duplicate on first paint is harmless but noisy in Test Events.

---

## Verify after deploy

1. Meta Events Manager → **Test Events**, enter the site URL.
2. Walk the funnel. Expect, in order:
   - `PageView` on each route
   - `TVC_CTAClick` on the landing CTA
   - `Lead` at assessment step 3 (**with an Event ID**)
   - `TVC_QualifiedLead` or `TVC_GrowthLead` on the result screen
   - `Schedule` on the thank-you page (**with an Event ID**)
3. Confirm each standard event shows an **Event ID** — that is what stops
   CAPI double-counting later.

## Do not

- Change any existing `fbq(...)` call or tracking helper.
- Add a second `fbq('init', ...)` anywhere — it causes duplicate events.
- Install the pixel via a tag manager on top of this; one install only.
