# TVC funnel, November rebuild (v2)

The live 5-step funnel, backed up here because it existed only in GHL.
The files in the parent directory are the older dark-purple build and are
NOT in use.

| Step | File | Root id | Lives at |
|------|------|---------|----------|
| 1 | 01-landing.html | `#tvc-root` | `/creatorcommunity` |
| 2 | 02-qualification.html | `#tvca-root` | `/booking-page` |
| 3 | 03-next-steps.html | `#tvcn-root` | `/next-steps` |
| 4 | 04-book.html | `#tvck-root` | `/book` |
| 5 | 05-thank-you.html | `#tvct-root` | `/thank-you-page` |

Note step 2 lives at `/booking-page` and step 4 at `/book`. The names are
the wrong way round: `/booking-page` holds the assessment, `/book` holds
the calendar. Worth renaming during the move to a custom host.

## Where each page sends people

- 1 landing  -> `BOOK_URL` -> step 2
- 2 assessment -> `BOOK_URL` -> step 4, or `NOT_FIT_URL` -> step 3
- 4 book -> the calendar's own Confirmation > Redirect URL -> step 5

## Known issues

- RESOLVED (2026-12-29): `RESCHEDULE_URL` on step 5 now uses the plain
  calendar link. It previously carried `?event_id=...`, so every visitor
  rescheduled one specific appointment.
- RESOLVED (2026-12-29): steps 2 and 3 now have their own inbound webhooks
  (`8ed07661...` and `cf7c87c9...`), replacing the shared one they used
  before. One webhook per page, matching the three lead magnets.
- Step 2 posts to its webhook on every answered screen. The post is gated
  behind `if (!email) return`, so posting starts only once an email exists:
  ~11-13 per person, not 14-16. Kept deliberately for per-screen drop-off
  data. GHL bills the Inbound Webhook trigger per execution.
