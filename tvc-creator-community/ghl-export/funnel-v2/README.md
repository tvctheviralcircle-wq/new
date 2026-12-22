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

- `RESCHEDULE_URL` on step 5 carries `?event_id=...`, which is one specific
  appointment's reschedule link, so every visitor reschedules that same
  booking. Should be the plain calendar link.
- Steps 2 and 3 still post to the old shared webhook `85c19506`. Each needs
  its own inbound webhook, as the three lead magnets now have.
- Step 2 posts to its webhook on every answered screen (~14-16 per person).
  GHL bills the Inbound Webhook trigger per execution.
