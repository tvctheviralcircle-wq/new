# TVC — Customer-facing email copy, Workflows 1–10

**Sender name:** The Viral Circle
**Sender email:** info@theviralcircle.io

Insert all merge fields from GHL's picker, never by typing them.

| WF | Workflow | Customer emails |
|---|---|---|
| 1 | Sample Waste Calculator | 1 |
| 2 | Community Starter Kit | 1 |
| 3 | Repeat Poster Playbook | 1 |
| 4 | Assessment | 0 — capture only |
| 5 | Assessment Completed | **0 — see gap note** |
| 6 | Assessment Abandoned | 1 |
| 7 | Not a Fit | 1 |
| 8 | Call Booked | 3 |
| 9 | No Show | 2 |
| 10 | Call Outcome | 1 |

**11 emails total.**

---

# WF1 — Sample Waste Calculator

*You already have a working version of this. Replace only if you want the
voice consistent with the rest.*

**Subject:** {{contact.first_name}}, here's where your sample budget is going
**Preheader:** Your numbers, run properly.

> You send **{{contact.calc_samples_per_month}} samples a month**.
>
> Here's what the maths says:
>
> **${{contact.spend}}** — what you spend on samples monthly
> **{{contact.neverCreators}}** — creators who never posted
> **${{contact.wasted}}** — the cost of those creators
> **${{contact.revenueLeft}}** — revenue left on the table
>
> Your weakest block is **{{contact.calc_weakest_block}}**.
>
> Most brands read that and assume they need to send more samples. Usually
> it's the opposite — the same samples, going to people who post twice
> instead of once.
>
> That's the whole problem a creator community solves.
>
> **[See if your shop qualifies →]**
>
> — The Viral Circle

---

# WF2 — Community Starter Kit

**Subject:** Your Creator Community Starter Kit
**Preheader:** Everything you need to get the first 50 creators posting.

> Here it is, {{contact.first_name}} 👇
>
> **[Open the Starter Kit →]**
>
> Start at section 2 if you're already sampling — the first section is for
> brands who haven't sent anything yet.
>
> One thing most brands get wrong: they recruit creators before they've
> worked out what makes someone post a second time. The kit covers that on
> page 6, and it's the part worth reading twice.
>
> — The Viral Circle
>
> *Sending {{contact.samples_per_month_band}} samples a month? Reply and tell
> me what's not working. I read these.*

---

# WF3 — Repeat Poster Playbook

**Subject:** The Repeat Poster Playbook
**Preheader:** Why creators post once and disappear — and what changes it.

> Here you go, {{contact.first_name}} 👇
>
> **[Open the Playbook →]**
>
> The short version: most brands treat a sample as a transaction. The
> creators who post three, four, five times are the ones who got something
> after the sample — a reason to come back.
>
> The playbook is how you build that without paying per post.
>
> — The Viral Circle

---

# WF5 — Assessment Completed — ⚠️ GAP

**No customer email currently exists.** Someone finishes the assessment,
qualifies, lands on the booking page — and if they don't book right then,
they hear nothing from you, ever.

Recommended addition, sent 30 minutes after completion, only if no
appointment exists:

**Subject:** {{contact.first_name}}, your result is saved
**Preheader:** Community score {{contact.community_score}}/100.

> You scored **{{contact.community_score}}/100** on the community
> assessment — {{contact.brand_name}} can support around
> **{{contact.est_community_size}} creators**, with roughly
> **{{contact.est_posting}} posting** inside 30 days.
>
> The next step is 30 minutes with James. He goes through your shop before
> the call, so it's a plan rather than a pitch.
>
> **[Pick a time →]**
>
> If the timing's wrong, that's fine — the result stays on file.
>
> — The Viral Circle

---

# WF6 — Assessment Abandoned

*Sends 2 hours after starting, only if they didn't finish.*

**Subject:** You stopped at question {{contact.assessment_last_step}}
**Preheader:** Picks up where you left off.

> You got as far as question **{{contact.assessment_last_step}}** and stopped.
>
> If it was the revenue question — that one's there because the answer
> changes what we'd recommend, not to screen anyone out. A brand doing
> $8k a month and one doing $80k need different things, and we'd rather
> say so than give you a generic answer.
>
> **[Pick up where you left off →]**
>
> Takes about three minutes from here.
>
> — The Viral Circle

---

# WF7 — Not a Fit

> ⚠️ **NO FIRST NAME.** This page captures email only — someone
> disqualified at question 1 never gave a name. Any `{{contact.first_name}}`
> renders as "Hi ,".

**Subject:** You're early — here's the playbook for when you're not
**Preheader:** What to have in place before your first sample goes out.

> You're not on TikTok Shop yet, so a creator community isn't the thing you
> need today. Worth saying plainly rather than selling you something that
> won't work.
>
> This is what to get right first, so that when you do start sampling you're
> not starting from zero.
>
> **[Open the playbook →]**
>
> When you're live and sending samples, reply to this email and we'll pick
> it up from there.
>
> — The Viral Circle

---

# WF8 — Call Booked

## 8a · Confirmation, immediately

**Subject:** Your slot is held, {{contact.first_name}} — 3 steps lock it in
**Preheader:** The calendar invite is the one that matters.

> You're on James's calendar for **{{appointment.start_time}}**.
>
> Your slot is **held, not locked**. Three things lock it in, about five
> minutes total:
>
> **1 — Watch James's 4-minute video.** What the call is, and what he'll
> look at in {{contact.brand_name}}.
> **2 — Accept the calendar invite in your inbox.** This is the one that
> actually locks your slot.
> **3 — Have your numbers ready.** Monthly GMV and samples per month.
>
> **[Finish the 3 steps →]**
>
> Can't find the invite? Check spam and promotions.
>
> — The Viral Circle

## 8b · 24 hours before

**Subject:** Tomorrow, {{contact.first_name}} — {{appointment.start_time}}
**Preheader:** James has already been through your shop.

> James has already gone through {{contact.brand_name}} ahead of the call,
> so he'll come with specifics rather than questions.
>
> If you haven't watched his 4-minute video yet, it's worth the time —
> brands who do get a sharper plan out of the 30 minutes.
>
> **[Watch it →]**
>
> Need to move it: **[reschedule]**
>
> — The Viral Circle

## 8c · 2 hours before

**Subject:** In 2 hours, {{contact.first_name}}
**Preheader:** Join link is in your calendar invite.

> Your call with James is at **{{appointment.start_time}}**. The join link
> is in your calendar invite.
>
> Worth having to hand: monthly GMV, and how many samples go out. That's
> what turns 30 minutes into a plan.
>
> See you shortly.
>
> — The Viral Circle

---

# WF9 — No Show

## 9a · Immediately

**Subject:** Missed you, {{contact.first_name}}
**Preheader:** Your shop review is done and waiting.

> James held the 30 minutes. Things come up — no issue.
>
> He'd already gone through {{contact.brand_name}} before the call, so that
> work is done and waiting. A new slot picks up from there rather than
> starting over.
>
> **[Pick a new time →]**
>
> — The Viral Circle

## 9b · Two days later, only if they haven't rebooked

**Subject:** Last one from me
**Preheader:** No hard feelings either way.

> Still worth 30 minutes if a creator community is on your list this
> quarter.
>
> If the timing's wrong, just reply and say so — I'll stop emailing and
> you can come back whenever.
>
> **[Pick a new time →]**
>
> — The Viral Circle

---

# WF10 — Call Outcome · Cancelled branch

**Subject:** Cancelled — want another time?
**Preheader:** Your shop review stays on file.

> No problem, {{contact.first_name}}.
>
> James's review of {{contact.brand_name}} stays on file, so a new slot
> picks up where this left off — you won't repeat anything.
>
> **[Pick a new time →]**
>
> If now isn't the right quarter, reply and tell me when is.
>
> — The Viral Circle

*The Showed branch sends an internal notification only — no customer email.*

---

# Links

```
Thank-you page   https://community.theviralcircle.io/creator-community-thank-you
Assessment       https://community.theviralcircle.io/creator-community-booking
Reschedule       https://link.omnii.co/widget/booking/hf5UpxtHWmu6jjqjcsfx
Starter Kit      https://theviralcircle.io/community_starter_kit
Repeat Poster    https://theviralcircle.io/repeat-poster-playbook
Calculator       https://theviralcircle.io/sample-waste-calculator
```

# Before sending

- **WF7 must stay nameless.** Check it renders with no gap.
- **Verify `info@theviralcircle.io` as a sender** in GHL, with SPF and DKIM
  passing, or the reminders land in spam — which defeats the point of them.
- **Send yourself one of each** and read them on a phone. Most of your
  audience opens on mobile.
