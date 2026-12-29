# Call Confirmation Center: Decisions Log

The source of truth for every decision about the Call Confirmation Specialist role. The SOP, the Close setup, the Zaps and the payout code all follow this file. If anything conflicts with it, this file wins until Sheila changes it.

Last updated: 2026-12-29 (rev 21). **The newest section is first and overrides anything older below it** (0000000000000000000, then 000000000000000000, then 00000000000000000, then 0000000000000000, then 000000000000000, then 00000000000000, then 0000000000000, then 000000000000, then 00000000000, then 0000000000, then 000000000, then 00000000, then 0000000, then 000000, then 00000, then 0000, then 000, then 00, then 0).

---

## 0000000000000000000. Update Dec 29, 2026 (rev 21): lost calls come from call-reviewer

From Sheila (Dec 29), after the weekly card showed 0 cancels for Dec 13-19 and Dec 20-26:

- **Why it was 0:** a lost call counted only when the lead landed in a Close recovery status, by that status. Many cancels never get one, and since Dec 14 Gino's 5:45 cancels were set to `No Show - Recovery`.
- **Source:** call-reviewer (`eod.calls`) first. Close's recovery status is the second check: it decides only when call-reviewer has no result for the call. If call-reviewer can't be read, the cards use Close and say so.
- **What counts:** only first-time 45-minute discovery calls with a closer, however they were booked (direct, setter-to-closer, O2C or a closer's own link). Setter calls and follow-up closer calls never count, also when Close put the lead in recovery for one. Closers' 15 and 30-minute links and leads who already had a held closer call don't count either.
- **Justin Wood** is a new closer who was on the setter calendar in December and set to himself. His 45-minute first calls ("<Name> || SMB Deal Hunter w/ Justin") are closer calls and count; his 15-minute setter calls don't.
- **Cancel:** cancelled before the call, whoever cancelled, 5:45 cancels included. **No-show:** the call time came and the lead didn't join. **Reschedule request:** the lead asked for a new time and hasn't rebooked; a no-show who asked for one by the time of the run counts here.
- **Not lost:** a call whose lead never landed in recovery and has another closer call after it (moved or rebooked). One person counts once a day.
- **By the day of the call**, not the day the lead landed in recovery. The cards also show how many reached Gino's recovery list and how many never did.
- **Why a lost call never reached Gino** (weekly and monthly cards), by whose step it was. **Automations** (Sheila and Jay): cancelled with no closer form, a "Cancel" form, or a No Show / Reschedule Request form that still didn't move the lead. **Closer:** a no-show with no form, or a form with another outcome such as Bad Fit. **Gino:** he logged "7. Wants a new time" but the lead wasn't moved. Do Not Contact and calls still inside the 24-hour delay are nobody's miss.
- **Where:** the weekly and monthly cards and the week line on Gino's Monday scorecard (`tracker/pipeline/lost.py`). The daily scorecard still counts leads the day they land; there, a No Show Gino set after his own cancel now counts as a cancel.
- Not changed: worked, rebooked, showed, speed to lead and the $50 bonus rules.

---

## 000000000000000000. Update Dec 14, 2026 (rev 20): a recovered call counts only if the lead was on it

From Sheila (Dec 14), after the weekly card showed 6 recovered calls that showed for Dec 6-12 ($300) when only 4 did:

- **Ronnie Patel (Dec 8) and Edward McGraugh (Dec 10) were not shows.** Ronnie's Zoom had only Solomon and his two notetakers, whose names used look-alike Cyrillic letters ("Firеflies.аі Notеtakеr"), so the bot filter counted a notetaker as Ronnie. Edward never joined the Zoom; Solomon reached him by phone afterwards and he didn't remember booking. Solomon's #closer-eod post and call-reviewer both said Showed. Corrected week: **4 showed, $200**. Since Nov 24 these are the only two recovered shows that change (9 to 7).
- **Edward in call-reviewer:** Sheila's reviewer overrides on Solomon's Dec 10 (eod.override): showed 4 to 3, no-show 1 to 2.
- **The rule for a call Gino rebooked (clean-cut):** the lead joined the Zoom (a guest on it, or a recording with 2+ speakers) = showed. They didn't join = no-show, even if the closer chased them by phone, unless an answered phone call with them around the call time ran **over 12 minutes**; that counts as a show. This holds whatever call-reviewer or #closer-eod say. Only when there's no Zoom data at all does the closer's word decide. Sheila's or Jay's word in the scorecard thread beats all of it.
- **Kevin James (Dec 9, Harry Whyte, 8 min phone call):** a no-show in the tracker (the tracker already had him as one; no bonus paid). call-reviewer keeps him as showed: he tried to join and had technical trouble, so Sheila doesn't want call-reviewer changed. Under the 12-minute rule none of Gino's 17 rebooks change beyond Ronnie and Edward: 7 showed in all.
- **Notetakers with look-alike letters** never count as a guest, for call confirmation and call recovery (`tracker/pipeline/showcheck.py`). Past call confirmation shows checked against the saved Zoom data: none change.
- **The daily scorecard lists each recovered show** in its Slack text on the day the new call was held (not when it was rebooked), numbered S1, S2 ..., with how the tracker knows and the lead's Close profile link. Sheila or Jay reply "S2 not a show" (or "S1 showed"), and "S2 not his recovery" when it wasn't Gino's doing (or "S2 his recovery"), in the thread; the next morning's tracker run saves their word (`rec_show_decision`), takes the $50 off where it no longer counts, and later runs never overturn it. This human check is how the tracker's categorization gets corrected over time.
- Not changed: call-reviewer's own categorization. It counts an answered phone call as "showed"; the tracker applies the 12-minute rule on top, only for Gino's rebooks.

---

## 00000000000000000. Update Dec 10, 2026 (rev 19): the scorecard in two sections

From Sheila (Dec 10): Gino's daily scorecard is a top section and a bottom section, so he puts his attention where his KPIs are.

- **Top: Call confirmation ("Your KPIs").** The seven tiles, the Monday "Last week's call confirmation" box and the "Reply with why" list. Only call confirmation items are numbered and need his explanation; the "X of 7 hit" pill counts only these.
- **Bottom: Call recovery ("Bonus · not a KPI"), smaller.** Discretionary work for his bonus. The scored day as one row: lost calls that day (no-shows, cancels, reschedule requests) -> leads he worked (that day's lost calls vs older lost calls + backlog) -> rebooked -> showed = bonus. Worked, rebooked and showed are everything he did that day, whichever day the call was lost (a rebooked call is held days later). Then a small row with his recovery steps.
- **Recovery items aren't explained.** They leave "Reply with why" and the numbered list in the Slack post, and show on a "To tighten up" list for coaching. On the Reviews tab they stay "Coaching only" (rev 18). This replaces rev 18's "Gino still sees his recovery items and explains them".
- **Tracker:** the daily recovery record adds `worked_new` (worked leads lost that day, not backlog), so the card can split "worked". Days saved before the first run with it show the total only.
- Lists on the card (lost-call reasons, not-worked reasons, coaching notes) are stacked bullets.

---

## 0000000000000000. Update Dec 9, 2026 (rev 18): call recovery reviews are "Coaching only"

From Sheila (Dec 9): recovery misses don't affect Gino's KPIs or pay, so she and Jay shouldn't have to decide them.

- **Reviews tab:** every call recovery row (D "Recovery miss" or "Recovery logging") with a blank decision is filled automatically: H "Coaching only", I "Call recovery: coaching only, doesn't affect KPIs or pay", J "Auto (recovery)". It no longer counts as a decision still needed.
- **Overrides:** a recovery miss dated on one of Gino's days off still gets the day-off "Excused". If Sheila or Jay decide a recovery item in #cc-gino, their decision replaces "Coaching only".
- **KPIs and pay:** unchanged. Recovery was already left out of KPI 1, KPI 2 and the gate (rev 10); "Coaching only" changes nothing there.
- **Scorecard:** unchanged. Gino still sees his recovery items and explains them, so he can avoid them next time.
- The 10 recovery rows that were blank on Dec 9 were marked "Coaching only" once, with Sheila's approval.

---

## 000000000000000. Update Dec 8, 2026 (rev 17): days off are left out of every KPI

From Sheila (Dec 8), after Gino's Nov 30 – Dec 1 days off showed his speed to lead (KPI 2) for that week at 49%: on a day he took off he isn't held to anything, so it doesn't count at all.

- **A day off isn't a working day.** Every checkpoint dated that day (welcome calls, follow-ups, day-before calls, 5:45 cancels) is left out of KPI 1 (confirmation score), KPI 2 (speed to lead) and the Weekly tab's gate, on both sides of the fraction. The Daily tab shows "Day off" in those columns. Rev 12 only excused those misses, which fixed KPI 1 but left KPI 2 counting every call due that day as late.
- **KPI 1 counts only misses that still count today.** Each miss is matched to its Reviews row by key. The old count (every Excused Reviews row that week, capped at "Missed") also counted Reviews rows for checkpoints that later stopped counting (e.g. the call was cancelled), and could hide a miss Sheila or Jay counted. Week of Nov 30: 100% before, 94.6% now (Jay counted Yuri Tadesse's Dec 3 5:45 cancel; Joseph Burns and Ameer Brown still to decide). Earlier weeks also change: Nov 9 and Nov 16 (ramp) 100% to 96.6% and 96.9%, Nov 23 97.5% to 95.9%. No bonus changes: the recovery bonus has had no gate since Nov 24.
- **KPI 2, week of Nov 30:** 49% (18 of 37) to 95% (18 of 19), so it's met.
- **Weekly tab gate** is worked out like KPI 1: days off left out, excused misses count as done.
- **Call recovery:** a day off isn't a business day. The 5-day sequence pauses over it, a reschedule request that lands that day has no 15-minute target, and a lead that lands that day doesn't count as landing in his shift for the speed-to-lead median.
- **Unchanged:** the misses on a day off still go on Reviews marked Excused (J "Day off (Slack)") as a record; no scorecard or pre-check for that day; logging errors still go to review, dated by the day the call was booked (Lee Schenk's, booked Dec 1, was logged on Dec 3).
- The Management tab isn't rebuilt by the nightly run, so its "First dialed within 15 min", "Misses you excused" and "Reviews still to decide" columns were updated once (with Sheila's approval) to add up the new Daily columns.

---

## 00000000000000. Update Dec 4, 2026 (rev 16): a day-before alert for calls the closer moved

From Sheila (Dec 4): instead of changing the smart views or the Zaps, the morning tracker run alerts Gino in #call-confirmation when a call the closer moved needs him, on the day before the new call time.

- **Which calls:** the "should reach Gino" calls of rev 15: the closer moved it 2+ days out, the new invite isn't accepted, and it isn't in his queue. In every Nov 22–28 case the closer moved the call at or after its start, when the lead was already in Call in Progress, so it never went back to Needs Confirmation.
- **When:** one alert per call, on the morning of the day before (the run starts at 5:41am ET). For a Sunday or Monday call, on the Friday before: those have no day-before call or 5:45 cancel in the SOP, so the alert only asks him to confirm. No alerts on weekends.
- **What it says:** "RESCHEDULED CALL - PLEASE CONFIRM TODAY", with the lead's name, email, call time (ET), closer and Close link.
- **Scoring:** from the alert on, the call is in his queue. The day-before call and the 5:45 cancel are scored as usual, there's no welcome or follow-up call before the alert, and the management card counts it as reached his queue.
- **Moved after the morning run** (e.g. on Friday for Monday): the afternoon pre-check thread lists it, unscored.
- Needs Sheila's standing approval for the nightly run to post in #call-confirmation; until then the run lists the alerts in its summary instead.

---

## 0000000000000. Update Dec 4, 2026 (rev 15): closer reschedules 2+ days out

From Sheila (Dec 4), after looking at the 10 Nov 22–28 calls that didn't reach his queue. A call the closer moves while already talking with the prospect is the closer's to confirm, **unless the closer moved it 2+ days out and the prospect hasn't accepted the new invite**: those still need Gino, and should reach his queue like a new booking.

- **The rule (option A).** A call that didn't reach his queue is:
  - **the closer's** when the closer moved it to the same or next day, the prospect accepted the new invite before the day before, or it was cancelled before the day before;
  - **should reach Gino** when the closer moved it 2+ days out (booked before the day before) and the new invite wasn't accepted by then. Chatting with the closer doesn't change that;
  - **a gap upstream** when it was a new booking (not a reschedule) with no Slack alert and no Needs Confirmation.
- **Nov 22–28:** 6 the closer's (Jay Dhanani, Yehuda, Ethan ×2, Sief, Rupa), 4 should have reached Gino (Jennifer Johnson, Grant Webster, Jason Spencer, DeShawn White), 0 gaps. Nov 15–21: 3 and 2. Nov 29–Dec 5 so far: 3 and 1.
- **Weekly and monthly card:** under "N didn't reach his queue", the card now splits them: the closer's (green), should reach Gino: workflow fix pending (amber), and upstream gaps (red). Once the Zap sends these reschedules to his queue they'll count as reached and the amber line goes to 0.
- **Stopgap until the Zap is fixed:** the afternoon pre-check thread in #cc-gino lists upcoming "should reach Gino" calls with their Close links, for him to confirm like a new booking. No new Slack posts. **Not scored**: while these calls come only from the pre-check list, they never count as misses.
- **The fix (open with Sheila and Jay):** when a closer reschedules a call to 2+ days out, the Zap should set Needs Confirmation - Reschedule and post the #call-confirmation alert, as it does for a new booking.
- Past rows get the split from `row_fixes.json` (`nq_kind`), so earlier weeks' cards show it too.

---

## 000000000000. Update Dec 4, 2026 (rev 14): which calls reached his queue (tracker fixes)

From Sheila (Dec 4), after Jay reviewed the 20 calls the weekly card for Nov 22–28 showed as "didn't reach his queue". 9 of them did reach Gino (and a 10th, Grant Webster's Monday 9am call, was in his smart view but happened before his shift). The tracker had them wrong. The card for that week now reads **138 scheduled → 128 reached his queue, 10 didn't**. The 10 that didn't were all moved by the closer while talking or texting with the prospect, so Gino didn't need to work them.

- **The Slack alert decides, however old the booking.** Each nightly run reads only the last 4 days of #call-confirmation, but it rebuilds calls booked up to two weeks earlier, so older bookings lost their alert and flipped to "Not in his queue" (Daniel Day, Tim Canaley, Jack Hatem, Edmond Roohinian). The run now adds every alert earlier runs saved in Supabase, and once a run has found a booking in his queue, a later run never takes it out.
- **Duplicate leads.** The booking Zap sometimes puts the booking on a new duplicate lead. The tracker now uses the lead named in the booking's own alert (Daniel Day, not his wife's lead), and counts the alert and the move to Needs Confirmation on any duplicate of the lead, including one merged away since (Close drops a merged lead's history; the copy saved in Supabase keeps it).
- **A call Gino moved himself on the phone counts.** If he was on a connected call with the prospect in the 30 minutes before the reschedule (Amrish Patel, Nov 20), the new call is in his queue and that call is its welcome call, even if he had already confirmed the old time.
- **Past rows are corrected once** (`tracker/pipeline/row_fixes.json`, made by `backfill.py` from the Supabase history; 25 rows from Nov 10 to Dec 2). A welcome call that becomes a miss is scored only from the KPI weeks (from Nov 23): Edmond Roohinian (already "Counts as a miss" by Jay) and Sanjay Pagidimarri (Nov 30, his day off, so excused). Three ramp-week rows that would now be misses (Bert Tong, Aj Hennessy, Daniel Duran) are not scored after the fact.
- **Still true:** calls the closer moves at or after the original call time, or after Gino confirmed, don't go back to his views, and he stays out when the closer is already in contact (rev 13).
- **Workflow gap found (not a tracker fix):** when a duplicate lead the Zap created is merged into the older lead, the older lead's status wins, so Needs Confirmation is lost and the call drops out of his follow-up and day-before views (Jack Hatem, Nov 25: merged at 2:40pm, never called again; the prospect told Harry "No one called"). Open with Sheila and Jay: re-set Needs Confirmation after a merge, and fix the Zap to find the existing lead before creating one.

---

## 00000000000. Update Dec 3, 2026 (rev 13): prospects already talking with the closer

From Sheila (Dec 3): the tracker kept flagging calls where Gino didn't reach out because the prospect was already in contact with the closer (replying to the closer, or telling the closer they got or accepted the invite). Jay excused every one (Nov 23 #1–6, Nov 24 #1–7, Nov 25 #1, #3, #4). **Gino doesn't need to reach out to those prospects, and they're no longer flagged.** This replaces the Nov 24/27 rule that he had to log Closer Confirmed for these to clear.

- **What counts as contact:** from the booking on, the prospect texted or emailed the call's closer (the Calendly host), or had a connected call (45 seconds or more) with them, as Close shows it. Any reply counts, not only a confirmation. Automated calendar and Calendly emails, and replies to anyone else (Helen's newsletter, another closer), don't.
- **What it clears:** the welcome or follow-up call when the contact was by the end of that day; the day-before call (contact by the end of that day) and the 5:45 cancel (contact before 5:45 MT) only when the contact was **recent: from two days before the day before** (for a Thursday call, from Monday 00:00 ET), so a prospect who replied once at booking and then went quiet still gets the day-before call and the cancel (Sheila, Dec 3); and marking the call Confirmed is valid logging ("Valid (in contact with the closer)").
- **Backtest (Dec 3):** against Jay's approved items in the Nov 23 and Nov 25 threads, the rule clears all 9 closer-contact items (Nov 23 #2–6, Nov 25 #1, #3, #4) and still flags Nov 23 #1 Edmond Roohinian, which Jay called a miss.
- **Closer Confirmed stays** for contact Close can't see (the closer's own phone, a DM): Gino logs it and the checks are cleared as before.
- **How the run finds it:** runbook step 7b pulls each checked lead's emails and calls alongside the texts it already pulls; `closer_contact.py` lists the contacts, build.py applies them. No judgment call. The contacts are saved to Supabase (`closer_contact`) so the afternoon pre-check skips them too.
- Items already on the Reviews tab keep whatever Sheila or Jay decided.

---

## 0000000000. Update Dec 3, 2026 (rev 12): Gino's days off

From Sheila (Dec 3). Gino logs time off in #sales-time-off ([channel](https://dylanhelen.slack.com/archives/C0BNBF35K7D)) with the "Sales Time Off" form (first and last day off).

- **No scorecard for a day he took off.** The morning scorecard sends nothing for that day: if Monday was his day off, Tuesday's run sends nothing; if Friday was, Monday's run sends nothing.
- **No afternoon pre-check on a day he took off** either: nothing is posted in #cc-gino and no one gets a DM.
- **The channel is read once, then only new posts.** The first run reads only the day before's posts, and adds Gino's one earlier post (Nov 26: Nov 30 to Dec 1) by hand instead of reading the history, since he only joined the channel on Nov 26; after that each morning run reads only messages newer than where the last one stopped, and adds them to the days off already saved. The pre-check also checks posts since the morning run, so a same-day post (e.g. a sick day) still stops it.
- **Every miss on a day he took off is excused**, because he wasn't working. The morning tracker run reads his posts and marks those Reviews rows Excused (J "Day off (Slack)"), on new rows and on rows still blank, so they never count against KPI 1. Recovery misses that day are excused too. The Daily tab notes the day.
- Logging errors still go to review. If Sheila or Jay decide one of that day's items in #cc-gino, their decision wins.
- A half day isn't a day off: those days are scored as usual and listed in the run summary. (Claude's default, pending Sheila.)
- His first post covers Nov 30 to Dec 1 (scorecards for those days were already sent). The next run fills any of those days' Reviews rows still blank; rows already decided stay as they are.

---

## 000000000. Update Nov 27, 2026 (rev 11): Nov 25 scorecard review

From Sheila's and Jay's review of Gino's Nov 25 scorecard ([thread](https://dylanhelen.slack.com/archives/C0CG28G7TQT/p1795703917997549)), and Sheila's request to update the rules from it (Nov 27). Where a rule below is Claude's recommendation that Sheila hasn't ruled on yet, it says so.

| # | What happened (Nov 25) | Decision / rule from now on |
|---|---|---|
| — | Jay replied "N - Confirmed" to every item, including #10, where Gino admitted the miss. | **Jay's "Confirmed" means he agrees with Gino's explanation of that item.** If Gino explained why it wasn't a miss, it's excused. If Gino admitted the miss, it **counts as a miss**. "Missed" = a miss. The morning run reads Gino's reply for that number to tell which (RUNBOOK step 4b). Before Nov 27 the run read every "Confirmed" as excused; none of those earlier items was one Gino had admitted. |
| 1, 3, 4 | Colin Mitchell, Peter Mosesian: Gino was texting or emailing with the closer, who confirmed. | Excused (Jay). Existing rule (SOP, Nov 13): when the closer confirms, Gino logs **Closer Confirmed**, which stops the welcome, day-before and 5:45 checks. Nothing changes in the tracker; Gino should log it. |
| 2 | Steve Miller: follow-up call not made; confirmed by text. | Excused (Jay). **The morning run now reads the prospect's texts for follow-up calls too**, not just day-before calls, 5:45 cancels and logging errors. A text saying they'll attend stops the follow-ups from then on (rule since Nov 19). |
| 5 | Loai Hekmat: "Call Confirmation Specialist activity logged, but no new booking found." | Excused (Sheila: compliant). Close shows Gino logged the activity on Nov 25 at 4:24pm ET and **deleted it** on Nov 26 at 12:47pm ET, after the Nov 26 run flagged it, so it no longer shows on the lead. **From now on an activity with no booking is flagged only if it's still there a day later, and only if Gino logged it.** One he deletes isn't an error. |
| 6, 8 | Brian Kenney, Joe Kay: backlog leads he first called Nov 23, before tracking started. On Nov 25 he did Day 2 (double dial only) and set the field to Day 2; the tracker restarted the count at Day 1 and flagged a missing text plus a "wrong" field. | Excused (Jay). **A backlog lead he started before tracking began picks up at the day his Call Recovery field says** on his first tracked day. The Recovery tab shows the earlier days as "Before tracking (his field)". |
| 7, 9 | Dipak Joshi, Priyanka Khanna: second dial answered for 30 seconds, with a recording, no outcome logged and no transcript. Gino says he left a voicemail. | Excused (Jay). **An answered call of 30–44 seconds with no outcome logged counts as the voicemail step**, labelled "Voicemail likely (no outcome logged)". This applies to confirmation checkpoints and recovery days alike. Under 30 seconds was already "Hung up before voicemail"; 45+ seconds with no outcome is still a conversation. Gino should log **"No Answer – Left Voicemail"** on these calls. (Claude's recommendation, pending Sheila.) |
| 10 | Stephen Wright: recovery Day 2 not called. Gino: he dialed fresh recoveries before follow-ups, so his follow-up smart view mixed them. | **Counts as a miss** (Gino admitted it; Jay confirmed). Gino now works follow-ups before fresh recoveries. |
| 11 | Fahim N: reschedule request not called; the lead asked to be reached after the holidays. | Excused (Jay). **When a lead asks to be contacted later, Gino creates a Close task on the lead for that date.** An open task already pauses the recovery sequence until its date (Nov 24 rule). Without the task it still shows as a miss for Sheila and Jay to decide. (Claude's recommendation, pending Sheila.) |


**From Jay's review of Gino's Nov 24 scorecard** ([thread](https://dylanhelen.slack.com/archives/C0CG28G7TQT/p1795606929345119)). Jay: "1–8 Confirmed … All good. Thanks!" Sheila left it to Jay and asked to hear about anything that keeps alerting when it shouldn't.

| # | What happened (Nov 24) | Decision / rule from now on |
|---|---|---|
| 1–6 | Peter Mosesian, Monica Y, Tim Canaley, Mike Lariza: the prospect was talking with the closer (texted Harry, asked Harry or Owen to resend the invite) and Gino marked them Confirmed without the day-before call or 5:45 cancel. | All excused (Jay). Gino said #2/#5 was a weak confirmation and he could have made the day-before call. That's hindsight next to a reason, not an admission, and Jay's "All good" excuses it. **Recurring pattern** (also Nov 23 #1–6 and Nov 25 #1, #3, #4): Jay excuses every "prospect is engaging with the closer, Gino marked Confirmed" item. Until Sheila decides otherwise, the rule stays: Gino logs **Closer Confirmed** in these cases, which removes the checks. |
| 7 | Ethan Menkin: logging. Moved to Confirmed with the invite not accepted; Ethan had only texted the closer "Yes I got it". | Excused (Jay). Same pattern as above. |
| 8 | Yehuda Schuster: "reschedule request speed: not called". The lead went to Reschedule Request – Recovery at 12:09pm ET Nov 24 and was corrected to No Show – Recovery at 2:11pm ET (the closer's EOD already said no-show). Gino started recovery the next day. | Excused (Jay). **When the recovery status is corrected before his first call, the corrected type applies.** A no-show has no 15-minute target, so no speed item. |

**Supabase check (Nov 27).** All 30 of Jay's decisions recorded so far match his replies. Two older items were recorded "unclear" although this log has them excused (Nov 16 #1 Dean B; Nov 17 #2 Inderjeet Harika, Sheila in a session). The morning run now takes decisions made in a session from this log when Slack alone is unclear (RUNBOOK step 4b).
---

## 00000000. Update Nov 24, 2026 (rev 10): call recovery tracking and pay

From Sheila, in the recovery design session (Nov 23–24). Full proposal and mockups: [`proposals/call-recovery/`](../proposals/call-recovery/README.md). This section replaces sections 2 (gate on the recovery bonus) and 7 (recovery) where they differ, and closes open items 1 and 2 (section 12) and E (section 0.6).

| Topic | Rule |
|---|---|
| **No gate on the recovery bonus** | Recovery is Gino's discretionary effort for the bonus. Nothing in recovery affects his base pay or base KPIs, and **the confirmation KPIs no longer gate the recovery bonus either**: every recovered call that shows pays $50. Sheila and Jay still approve the week on Tuesdays. Recovery steps are tracked and shown for coaching only. |
| **Counts from** | Recoveries from **Nov 24** (once the routine is turned on). |
| **Where recoveries book** | Every recovery (no-show, cancel, reschedule request) books on the **closers' round robin**, `sdrb_c2_startnow` (Calendly event "Discovery Call with SMB Deal Hunter Pro - O2C"). The setter calendar (`emorg_intro`) is no longer used for recovery. |
| **Credit** | All of: (1) Gino touched the lead after it entered recovery and before the rebook; (2) the new call is on the round robin; (3) **Calendly names Gino as the scheduler** (`invitee_scheduled_by` = his Calendly user `users/a657209b-e5aa-4e23-b2e8-d9699363b19b`): he books it himself while logged in and never sends the link; (4) nobody else tried to rebook the lead in between. Tested Nov 24: Sheila's own booking on the round robin recorded her as scheduler; public-link bookings record nobody. |
| **Pays** | $50 when the lead **shows** to that rebooked call ("showed" source order as section 9), once per original lost call. Max 2 rebooks per person; if the rebooked call no-shows, the same case reopens. Bonus week = the week the call shows. |
| **Lost calls (a row on the tracker)** | A lead lands in recovery: lead status `No Show - Recovery`, `Cancelled - Recovery` or `Reschedule Request - Recovery`. **His own 5:45 day-before cancels count.** Backlog leads get a row the first time he touches one. Lost calls found only by the Zoom backstop (the closer never moved them) are shown, flagged and **not scored**; he can label them and work them, and a rebook that shows still pays. |
| **5-day sequence** | Starts at **his first attempt**, not when the lead lands in recovery. Day 1: call, double dial, recovery voicemail, Day 1 text for the type. Day 2: double dial unless they pick up. Day 3: double dial, Day 3 voicemail and text. Day 4: double dial unless they pick up. Day 5: double dial, breakup voicemail and text, then stop. Ends early on a rebook or "Not Interested". A callback (an open Close task on the lead) pauses it until the task's date. If the closer is already rescheduling, Gino stays out; he takes over if the closer sent their own link and the lead hasn't replied in 24 hours. |
| **Reschedule requests** | One that comes in during his shift is tracked for a call within 15 minutes. One that comes in overnight has no speed target: it's due as Day 1 on his next shift. |
| **Speed to lead (Sheila, Dec 4)** | Information only. From when the lead lands in a recovery status (that's when it shows in his smart view and Slack, usually about 24 hours after the lost call) to his first call. Split by whether it landed during his shift (weekdays 11am–8pm ET), where the aim is under 15 minutes, or outside it. Saved on each lost call in Supabase (`recovery_row`: `stl_minutes`, `stl_in_shift`), and as weekly medians on the lost-this-week funnel (`recovery_week` / `recovery_week_sun`: `stl_in_median`, `stl_out_median` and counts). Both weekly cards show it under "worked". Backlog leads aren't included. |
| **Logging** | The **Call Recovery** field each day (Day 1–5, Not Interested, Rebooked; Sheila renamed Day 3 and added Not Interested on Nov 24; no callback option). A **Call Confirmation Specialist** activity when he rebooks. |
| **Tracker** | New Recovery tab after Sheila's divider tab **"Call Recovery>>"** (renamed Nov 24). Daily/Weekly get recovery columns. Management's "Recovered calls that showed" is a **live formula** (Management → Daily → Recovery rows), never typed in. Recovery misses go on Reviews with a "Recovery" label; decisions are for coaching and never change the bonus. |
| **Scorecard** | Tue–Fri: a recovery row (steps: reschedule requests in 15 min, Day 1 full sequence, Days 2–5 on schedule, logging; results that day: rebooked by Gino, recovered calls that showed, bonus). The "X of 7 hit" pill counts confirmation only. On the **Monday card only** (Tue–Fri cards stay short), two funnels for last week (Sheila, Nov 24), with one bonus tile spanning both: **lost this week** (lost → worked → rebooked → showed → still ahead, and the bonus) and **older lost calls + backlog** (worked → rebooked → showed → still ahead). The lost-this-week row's label splits the lost calls into no-shows, cancels (his 5:45 cancels included) and reschedule requests, by the recovery status the lead landed in (Sheila, Nov 30). Still ahead = rebooked calls not held yet, part of rebooked. Showed counts the week the call is held, so all shows × $50 = the bonus. On the Recovery tab, a day after the lead was rebooked shows N/A; the day it was rebooked shows what Gino did and who booked it (Gino, or the lead through the public link). |

---

## 0000000. Update Nov 24, 2026 (rev 9): confirmed by phone or text is valid logging

From Sheila, Nov 24.

| Topic | Rule |
|---|---|
| **Confirmed by phone** | If the prospect verbally confirmed on the call (yes to the day and time, "I'll be there") and Gino logged them accepted (field 1, 3 or 9, or status Confirmed) before the calendar invite was accepted, that's **not a logging error**. No technical problem is needed. Gino usually also logs the outcome "Confirmed not Accepted" or field 5 and leaves a note. Those point to the call, but **the call transcript is the proof**: the morning run reads it and records "Valid (confirmed by phone)". No connected call, no transcript, or no clear confirmation ("I'll check my email") is still a logging error for Sheila and Jay. |
| **Confirmed by text** | Unchanged and confirmed: when the prospect texts that they'll attend, Gino logs them accepted, as he's been told. That's valid ("Valid (confirmed by text)", since Nov 18). |
| **Pre-check** | It doesn't read transcripts or new texts, so these can still appear there. It tells Gino there's nothing to do when he spoke to them or they texted; the morning run decides. |

---

## 000000. Update Nov 20, 2026 (rev 8): work after his shift counts; afternoon pre-check

From Sheila, Nov 20.

| Topic | Rule |
|---|---|
| **Work after 6pm MT** | Anything Gino does after his shift still counts. Every checkpoint looks to **midnight MT** of its day: welcome and follow-up calls (already), and now day-before calls, prospects confirming by phone, and the 5:45 cancel (a cancel after 6pm MT on the day before counts as done). Until Nov 20 the day-before call stopped at 6pm MT. The 5:45 cancel is still due at 5:45: a call after it doesn't excuse a missed cancel unless the prospect accepts or confirms by phone. |
| **Afternoon pre-check** | Weekdays by 5:30pm MT, a post in #cc-gino tags Gino with what would show as a miss on the next scorecard if nothing changes, and the 5:45 cancels coming up (`precheck/ROUTINE.md`). It's information only: no deadline, and it decides nothing. The morning run still decides. From Nov 23 the channel post is one sentence (day, activity time, counts) and the list goes in a thread reply under it, so it doesn't fill the channel. |

---

## 00000. Update Nov 19, 2026 (rev 7): SOP update for follow-ups and next-day bookings

From Sheila's SOP update (written Nov 18; Gino told the night of Nov 18). Decided with Claude on Nov 19.

| Topic | Rule |
|---|---|
| **Daily follow-up calls** | A call booked 2+ days out (booked before the day before) whose invite isn't accepted gets a call **every weekday** after the welcome call, until they accept or it's the day before. Double dial, then a voicemail if there's no answer. **No text.** Not due once they accept, confirm by text, or the closer or a setter confirmed, or if the call was cancelled. Scored from **Nov 19** (nothing earlier). **Counts toward KPI 1** like the other checkpoints. Gino works these from the Close smart view "Call Confirmation - Follow-up" (https://app.close.com/leads/save_urBC1kUukukmvDC15hu7tv6qOaZZKusQLLCZYlZa8by/, created by Sheila Nov 19). |
| **Texts for bookings made 2+ days out** | Only on the day before: double dial, voicemail, then the day-before confirmation text, then the 5:45 cancel if they still haven't accepted. Example: booked Wed for Sat. Wed welcome call and Thu follow-up with no text; Fri day-before call and text; not accepted by 5:45 Fri → cancel and send the day-before cancel text. |
| **Booked the evening before the day before** (e.g. Tue 10pm for a Thu call) | Booked 2+ days out. His first call is on the day before, so it's also the day-before call: it needs the day-before text, and the 5:45 cancel still applies. The smart view shows it as an overnight booking, so Gino may treat it like one; the tracker still expects the text (from Nov 19). |
| **Next-day bookings** (booked today for tomorrow) | The welcome call is also the day-before call: double dial, then the next-day voicemail. **No text** (the closer is texting them). **Never cancelled**, even if not accepted by 5:45. If Gino cancels one anyway, the tracker's 5:45 Result says so (not a miss). |
| **Monday calls** | No weekend shift, so no day-before call or 5:45 cancel. Follow-ups run through Friday (no text, no cancel). Anything left for the weekend isn't a miss. |
| **Hung up before the voicemail** | Still double dial. On a day-before call, still send the text. |
| **Welcome call script** | The "I'm your point of contact if you need to reschedule or cancel" line is removed (Gino doesn't text the lead). |
| **Call Confirmation outcome 2** | The Close option keeps its old name ("Welcome call – no answer: voicemail and text sent") so leads already logged with it keep their value. For welcome calls it now means voicemail left; no text is needed. |
| **Confirmed** | The invite is accepted, or the prospect texts that they'll be on the call (already the Nov 13 rule). |
| **Recovery booking** | Reschedule requests: book with the closers (round robin, `sdrb_c2_startnow`). No-shows and cancels: book on the setter calendar. If the closer already spoke with the lead, don't book; the closer recovers them. |

---

## 0000. Update Nov 18, 2026 (rev 6): Nov 17 scorecard review

**How reviews get decided from now on (Sheila, Nov 18):** Sheila and Jay decide every scorecard item in its #cc-gino thread (by end of the workday, after Gino explains around noon ET), "excused" or "still a miss", by number. The next morning's tracker run reads the thread and fills the Reviews tab (H-J) for them, including "Counts as a miss". They no longer edit the Reviews tab by hand; they open the tracker only to approve the week on the Management tab, **on Tuesdays** (Friday's card posts Monday and is decided that day, so the week is complete after Tuesday's morning run). They aim for a reply convention (`3, 5 excused - reason` / `7 miss`), but the run also reads free text. If they ever seem to disagree, the run reads the whole thread for the final word.

**From Sheila's review of Gino's Nov 17 scorecard** ([thread](https://dylanhelen.slack.com/archives/C0CG28G7TQT/p1795002144893109)):

| # | What happened (Nov 17) | Decision / rule from now on |
|---|---|---|
| 3, 5, 6 | Jessamyn Wilkinson, Michael Nunez, Neal Gustafson: welcome call missing only the text. | Excused. **The no-text rule for welcome calls applies from Nov 17**, not Nov 18. |
| 2 | Inderjeet Harika: both dials logged busy, 0 seconds; Gino's call note says "straight disconnect, didn't even ring", so no voicemail was possible. | Excused (Sheila, in a session). **A dial that never rang (busy/blocked/failed, 0 seconds) excuses the voicemail step.** **Before anything becomes a miss, read Gino's call and lead notes and check them against the Close activity**; a note the activity backs up excuses the step, otherwise the note goes on the Reviews row. |
| 4 | M Dwivedi was DQ'd from outbound and booked a D2C call themselves right away. | Excused (edge case). |
| 1 | Atembeoh Anu confirmed by phone, then rescheduled with Harry; the new booking was never called. | Miss stands. **After a reschedule, treat it as a new booking and call again.** (Already how the tracker counts it.) |
| 7, 8 | Lonnie Lockwood: no day-before call and no 5:45 cancel. | Misses stand (Gino agreed). |
| 9, 10, 11 | Elias Uddin texted "accept"; Franklin Steven texted "I will be there"; Jigya Dhamija tried to accept several times and Calendly errored. | Not logging errors. **A prospect's text saying they'll attend makes logging it accepted valid.** Before calling a logging error, read the texts between Gino and the prospect and his notes on the lead, not just the transcript. |

---

## 000. Update Nov 18, 2026 (rev 5): Nov 16 scorecard review and the sales leadership call

**From Sheila's review of Gino's Nov 16 scorecard** ([thread](https://dylanhelen.slack.com/archives/C0CG28G7TQT/p1794915785391219)):

| # | What happened (Nov 16) | Rule from now on |
|---|---|---|
| 2 | Edgar Parrado declined the invite on Sunday, before Monday's shift. Gino logged 8 and didn't dial. | **Cancelled before he reached them = no welcome call needed**, if the prospect cancelled the call or declined the invite before his first dial and he logged Call Confirmation 8. |
| 3 | Richard Davidson booked at 7:53pm ET. Gino dialed and confirmed him at 8:01pm ET, just after his shift. The tracker stopped looking at shift end. | **Look at the whole day, not just his shift.** New bookings are only due during his shift, but he keeps working, so a call made later the same day counts (to midnight MT). |
| 4, 5 | Atembeoh Anu and Stephen Wright confirmed by phone on the day before. Gino didn't cancel and wrote a note in Close. | Already the Nov 16 rule (spoke and confirmed by phone on the day before = no 5:45 cancel). The tracker clears them; only the old Reviews rows needed excusing. |
| 1 | Dean B (call Mon 12pm ET) dropped out of his smart view at 12pm, before Gino reached him (see below). | Excused: a smart view issue. Sheila added a meeting-time column to "Call Confirmation - New Booking" so he can sort and work the soonest calls first. |

**From the sales leadership call (Nov 18):**
- **Welcome calls: no text.** For new bookings and overnight bookings, a no-answer needs double dial + voicemail only. Day-before calls still need double dial + voicemail + text. The tracker applies this to welcome calls due from Nov 18 (moved to Nov 17 in rev 6).
- **No 5:45 cancel for next-day bookings.** The closer's slot can't realistically be refilled that late, and a short booking window goes with higher show rates. Calls booked 2+ days out that still aren't accepted at 5:45pm MT the day before are still cancelled. Nothing wider (Sheila, Nov 18: not "within 48 hours"). In the tracker this is the same as the Nov 13 rule "never cancel a booking made that same day": a call booked for the next day is booked on the day before.
- **Outreach to next-day bookings:** drop "Our system will cancel if not accepted". Ask them to accept the invite and to be on a laptop for Zoom. Calls booked 2+ days out keep the cancel language, because they can still be cancelled.

**Dean B (Nov 16), what happened:** Gino started dialing at 10:57am ET. Dean was booked Saturday 9:57pm ET for Monday 12pm ET and sat in "Call Confirmation - New Booking" at shift start (status Needs Confirmation, field blank). That view sorts by the newest status change first, so Saturday's bookings were at the bottom of a weekend's worth of new bookings. Gino worked newest to oldest and reached Saturday's bookings at about 12:13pm ET. At 12:00pm ET Dean's status moved to "Call in Progress", which took him out of the view before Gino got there. So he didn't start late; the view's sort order put the soonest call last. Fixed Nov 18: the view has a meeting-time column, and he works soonest first.

---

## 00. Update Nov 16, 2026 (rev 4): scoring rules from the Nov 13 scorecard thread

Gino explained all 8 items on his Fri Nov 13 scorecard in #cc-gino ([thread](https://dylanhelen.slack.com/archives/C0CG28G7TQT/p1794829426885189)). Sheila (Nov 16): every explanation makes sense, keep doing what he did, all eight are compliant, and the tracking rules should change to match. The tracker (`tracker/pipeline/build.py`), the scorecard and the Definitions tab now follow these rules:

| # | What happened (Nov 13) | Rule from now on |
|---|---|---|
| 1, 2, 4, 6 | The prospect picked up and hung up, or the call dropped, before he could leave a voicemail. He sent the texts. | **Hung up or dropped before voicemail = a step he couldn't do**, like "No VM option". The double dial and the text are still required. The tracker reads it from Close: an answered dial with no voicemail, under 30 seconds or logged "No answer / hung up". |
| 4, 6 | He left a voicemail earlier, then made one last call right before the 5:45 cancel without a second voicemail. | **One voicemail per checkpoint is enough.** The last call before the cancel needs no voicemail. The cancel text follows it. |
| 3 | The prospect called him back right after he dialed and confirmed on the phone. | **His calls right before the 5:45 cancel, and a prospect calling him back, count toward the day-before call.** The day-before window now runs to the end of his shift (6pm MT), not 5:45. |
| 5 | Booked overnight for the next day, so the welcome call and the day-before call were the same calls and showed up twice. | **One shift, one checkpoint.** When the welcome call falls on the day-before shift, it covers the day-before call. |
| 7 | He reached the prospect on the day before, who said they had accepted (it didn't show in Close). He noted it in Close and didn't cancel. | **Spoke and confirmed by phone on the day before = no 5:45 cancel.** He logs the outcome "Conversation: Confirmed not Accepted" and a note. The 5:45 cancel is for prospects he couldn't reach. |
| 8 | He cancelled at 5:45 as the process says; Calendly recorded the prospect as the canceller. | **Any cancel on the day before counts as the 5:45 cancel**, whoever Calendly names. Cancelling through the prospect's link records the prospect's name. |

- The Management tab caps "Misses you excused" at "Missed", so a Reviews row excused by hand that the new rules also clear isn't counted twice. (Replaced Dec 8, rev 17: only misses that still count today are matched to their Reviews row.)
- Reviews rows already on the sheet are never rewritten. The eight Nov 13 rows still need "Excused" in column H (Sheila is doing this).
- "Confirmed = invite accepted" still holds for everything else. A spoken confirmation on the day before only removes the 5:45 cancel. It isn't an accepted invite, so he logs it as 5 (Spoke – not accepted yet), not 1, 3 or 9.

---

## 0. Updates Nov 10–13, 2026 (rev 3): live operation and the tracker

Gino Binoy started as Call Confirmation Specialist on **Tue Nov 10, 2026**. These decisions came from Sheila (with Jay) in the tracker build session and in #cc-gino. Where they differ from sections 1–12, this section wins.

### 0.1 Scope and cadence (replaces sections 1 and 6 where they differ)
- **Who he calls:** only discovery calls booked directly with an Enrollment Advisor from the Typeform (the direct discovery Calendly event type). Skip S2C (setter-booked) calls and Enrollment Advisor follow-ups. See [`SOP.md`](SOP.md).
- **Three checkpoints per call:**
  1. **Welcome call.**
     - Booked during his shift: first dial within 15 min.
     - Booked overnight: first dial within 30 min of his next shift starting.
     - Not needed if the invite was already accepted when it was due.
  2. **Day-before call**, if the invite still isn't accepted.
  3. **5:45pm MT day-before cancel**, if still not accepted by then.
- **The 5:45 cancel:**
  - Never cancel on the day of the call.
  - Never cancel a booking made that same day.
  - Only cancel next-day calls that are still unaccepted after his calls, voicemails and texts.
  - Bookings made after 5:45pm MT the day before are exempt.
- **Fridays:** the day-before call and 5:45 cancel cover **Saturday calls only**. Sunday and Monday calls have no day-before call or 5:45 cancel.
- **No touch 2–3 hours before the call.** The SOP doesn't include one, which closes open item 4.
- **Closer or setter already confirmed:** he doesn't call, and logs Closer Confirmed / Setter Confirmed. If they book again and the closer didn't reach them, it's a fresh booking.
- **Every touch:** double dial → no answer → voicemail + text. Email is no longer part of the sequence (section 3).
- **Steps he can't do aren't misses:** no voicemail option, a full mailbox, a text that won't send, a call hung up or dropped before the voicemail (rev 4).
- **Only what was in his queue counts.** A call counts if it reached him through the #call-confirmation Slack alert or the Close smart views. Calls that never reached him don't count against him. A call rescheduled while the lead was still in Needs Confirmation counts as in his queue, and a call he had with the lead in the 30 minutes before the reschedule is its welcome call (Sheila, Dec 3, 2026).

### 0.2 Confirmed and logging
- **Confirmed = invite accepted.** This hasn't changed.
  - Exceptions are approved case by case by Sheila or Jay, in #cc-gino or directly. Examples so far: a spoken confirmation when the prospect's calendar couldn't accept (Outlook), a same-day booking confirmed by text, and the Nov 12 calendar outage.
- **Confirmed by text (Sheila, Nov 13):** if the prospect texts that they'll be on the call (e.g. "See you Friday!"), that counts as confirmed from then on.
  - No day-before call or 5:45 cancel is needed after it.
  - A question, a thanks on its own, a reaction or a reschedule request doesn't count.
  - The SOP still says "Nothing else counts, not even a friendly reply to their Advisor's text"; that line needs updating to match.
- **Call Confirmation field:** options 1–9, plus Closer Confirmed and Setter Confirmed. The new options are:
  - 8 = cancelled before he reached them;
  - 9 = accepted before he reached them.
- **Lead status:** he changes Needs Confirmation → Confirmed by hand. There's no automation (Jay, Nov 13).
- **Logging check:** whenever he records an invite as accepted, the tracker checks it against Close's calendar response emails at that moment.
  - What counts as recording it accepted: field 1, 3 or 9; the "Confirmed and Accepted" outcome; or moving the lead to Confirmed.
  - If the invite wasn't accepted at that moment, his call transcript is read. A prospect who confirmed and had a technical problem accepting is a valid exception.
  - Anything else is a logging error, and Sheila and Jay judge it.

### 0.3 Weekly KPIs and bonus (replaces the gate in sections 2–3)
**Not in the SOP yet; Sheila is keeping them out until they're final.** The tracker uses these for now:
- **Week:** Monday to Sunday. The KPIs count from the **week of Nov 23**. Earlier weeks are ramp: recovered shows pay $50 with no KPI check.
- **KPI 1:** 100% of checkpoints finished, after excused misses.
- **KPI 2:** at least 85% of during-shift welcome calls first dialed within 15 minutes. The margin allows for meetings.
- **KPI 3:** zero logging errors that Sheila or Jay count as a miss. Every logging error is flagged for their decision.
- **Bonus** = recovered calls that showed × $50. Sheila and Jay both sign off each week on the tracker's Management tab.

### 0.4 Who decides what counts
- **Reviews tab:** every miss and logging error is listed for Sheila or Jay to mark "Counts as a miss" or "Excused". A blank decision on a miss counts as a miss; a blank on a logging error holds the week at "Waiting on review".
- **Approvals in #cc-gino count.** If Sheila or Jay already approved a specific lead there, the tracker marks that lead's rows Excused, with a link, and never overwrites a decision.
- **General rules from #cc-gino are hints only.** They're noted on the row, and Sheila and Jay still decide.

### 0.5 Tracker and data
- **Tracker:** the Google Sheet "Call Confirmation Tracker (Gino)" (`1R4l1Szm7cxfu70sBxGpWsJncsu0mlyFPiwatJg6Kdsk`).
  - Tabs: Management, Reviews, Calls, Daily, Weekly, Definitions, Data Sources.
  - Sheila also keeps two tabs of her own, "Call Confirmation>>" and "Call Recovery" (for later).
- **Nightly update:** 8:00pm MT every day, weekends included. Nothing is due on weekends, but his activity is recorded.
  - It runs as an unattended scheduled task following [`tracker/RUNBOOK.md`](../tracker/RUNBOOK.md).
  - On Sundays it posts a review reminder in #cc-gino for Sheila and Jay.
  - Management!A5 shows when the tracker was last updated, so stale data is obvious.
- **Where the data comes from:** the #call-confirmation Slack alerts and Close smart views first; Calendly and Close fill the gaps.
- **"Showed":** #closer-eod first, then Zoom attendance (section 9 still applies). In 3–5 days Sheila will confirm whether this is the right source.
- **History:** everything each run reads is kept in Supabase setter-data, in the `call_confirm_*` tables (schema: [`tracker/supabase/call_confirmation_schema.sql`](../tracker/supabase/call_confirmation_schema.sql)).
  - That covers Close, Calendly, Slack, the tracker's rows, Sheila's and Jay's decisions, and a copy of every tab after each run.
  - The nightly run only adds or updates rows; it never deletes.
- **Standing approvals** for the unattended run are listed at the top of the runbook.

### 0.6 Still open
| # | Item | Owner |
|---|---|---|
| A | KPIs and bonus wording for the SOP | Sheila |
| B | Lead status rule: does "unreachable, then accepted before contact" also go to Confirmed? (Gino's restatement only got a ✓ reaction) | Jay |
| C | Invites that arrive late: whether to widen the 15-minute speed-to-lead window | Sheila |
| D | Confirm the "showed" source (#closer-eod vs. the EOD Tracker vs. the Sales Tracker) | Sheila, around Nov 16–18 |
| E | The Call Recovery tab and recovery tracking; the daily scorecard | Later |

---

## 1. Role and scope

- **Role:** Call Confirmation Specialist. A dedicated confirmation-and-recovery role, separate from inbound and outbound setting.
- **In scope (as of Oct 27):**
  - Confirm **all booked closer calls**: any **45-minute** meeting booked with someone on the closer roster, whichever Calendly link was used (`emorg_startnow` is the main one, but there are dozens of 45-minute closer event types). This includes rebooks from recovery.
  - **Excluded:** the closers' 30-minute follow-up calls, which closers manage themselves.
  - Recover **no-shows, reschedules and cancellations**.
- **Out of scope for now:** confirming inbound setter calls. That's a later expansion.
- **Location:** Alberta, Canada (Mountain Time).
- **Shift:** 9am–6pm MT (11am–8pm ET). Monday to Friday unless changed.
- **Accounts needed:** a new Close seat, a Slack account and Calendly access.

## 2. Pay

| Item | Decision |
|---|---|
| Base | $2,000 per month for confirmation work |
| Recovery bonus | $50 per recovered set that **shows**. A rebook alone earns nothing. |
| Repeat recoveries | $50 **once** per original lost call, even if the lead needs several recoveries before showing |
| Time limit | None. The recovered call can show any time later and still pay. |
| Gate | **Weekly** 100% confirmation-attempt KPI. One missed attempt forfeits that week's recovery bonus. |
| Gate week | Monday to Sunday |
| Payout cadence | Base paid monthly. The bonus is calculated week by week against the gate and paid monthly with the base. |
| Approval | **Sheila + Jay** approve each payout report before payment |
| Ramp | Onboarding starts around Tue Nov 3. During the ramp, recovered shows earn $50 with **no gate**. The date the gate starts counting fully is **to be decided after he joins**. |

## 3. Confirmation attempt (the 100% gate)

An attempt is this sequence, always in this order:

```
1. Dial (always first)
   ├─ Conversation → attempt complete
   └─ No answer → 2
2. Voicemail + text
   ├─ Behavior change → attempt complete
   └─ None → 3 (after 2 hours)
3. Email → attempt complete (sequence exhausted)
```

- **Behavior change** = the prospect **accepts the calendar invite**, **reschedules** or **cancels**.
- A written "yes" by text or email is **not** a behavior change. The specialist still has to get the invite accepted. An unaccepted invite usually means it isn't showing on the prospect's calendar, so the specialist fixes that, resending it if needed.
- **Email timing:** 2 hours after the voicemail + text if nothing changes. Immediately if the call starts in less than 2 hours.
- **A cancel** during confirmation starts cancellation recovery right away.

## 4. Confirmed (the ~80% target)

- **Confirmed = calendar invite accepted.** Nothing else counts.
- Target confirmation rate: about 80%, measured as confirmed calls ÷ booked closer calls.

## 5. Speed to lead

- First dial within **15 minutes** of a closer call being booked, during working hours.
- Bookings outside working hours: first dial within 30 minutes of the next shift starting.

## 6. Pre-call confirmation cadence

For each booked closer call, until the invite is accepted:

1. A full attempt sequence within 15 minutes of booking.
2. A full sequence on the morning of the day before the call.
3. A full sequence 2–3 hours before the call.
4. If still not accepted, mark the call **Unconfirmed**.

## 7. Recovery

### Who earns the $50
- The specialist earns credit if they made **any contact logged in Close** after the lost call and before the rebook, **whoever did the booking**. That includes the prospect rebooking themselves through a link.
- **Every** no-show, cancel or reschedule is eligible, however early it happened.

### Triggers
| Type | Trigger | Specialist's action |
|---|---|---|
| No-show | The closer owns the first 10 minutes: text at minute 2, call at minute 4, email at minute 5, "missed each other" at minute 10. Then the closer moves the opportunity to **`No Show/Cancel`** in the Sales pipeline. | Follow up the **next business day** from the smart view or Slack alert. |
| Reschedule request (before the call) | The closer moves the opportunity to **`Reschedule Request`** in the Sales pipeline | Call **immediately** to rebook |
| Rescheduled on the calendar | A Zap alerts the specialist | Call and confirm the new time (full confirmation cadence) |
| Cancellation | A cancel caught during confirmation, or a calendar cancel | Recover |

### Pending Jay's input
- **Cancellation recovery cadence:** to be decided after Sheila checks the current closer workflow with Jay.
- **How long no-show recovery runs** before the lead goes back to nurture: pending Jay.

## 8. Show-rate counting (closer calendars)

The cutoff is **12:00 a.m. on the day of the call**.

| Event | Timing | Counts as scheduled? | Outcome |
|---|---|---|---|
| Cancel | Before the cutoff (a day or more ahead) | No, removed | — |
| Cancel | After the cutoff (same day) | **Yes** | **No-show** |
| Reschedule | Before the cutoff | No, removed | — |
| Reschedule | Same day, **before** the call time | No, removed | — |
| Reschedule | **After** the original call time | **Yes** | **No-show** |
| No-show | — | Yes | No-show |

- Reschedules are logged against the **lead record in Close**, not the closer.
- Worked example (Owen, 5 calls on 10/1, 4 held): a cancel on 9/30 → 4 scheduled / 4 live. A cancel on 10/1 → 5 / 4. A reschedule on 9/30 → 4 / 4. A reschedule on 10/1 before the call → 4 / 4. A no-show that reschedules after the call time → 5 / 4.
- This show rate is the main measure of the specialist's performance.

> Note: the separate pre-call behavior taxonomy (3+ days' notice = don't count) is **not** used for the bonus. Every recovery type is bonus-eligible (section 7).

## 9. Source of truth for "showed"

In order:
1. **`#closer-eod`** in Slack (C06RE8S1L4V). Nero's per-lead EOD lines link to Close leads.
2. **EOD Tracker** Google Sheet (`11PnemLh8wDT-baqbYBcW3cw0zv4vl82J7NumHTh7dCc`). Columns W–AB (`follow_ups`, `showed_leads`, `no_showed_leads`, `cancelled_leads`, `rescheduled_leads`, `follow_up_leads`) list Close lead links, so matching is by lead ID. Rows that Nero marks `Needs confirmation` leave the counts blank, and Slack corrections don't flow back to the sheet.
3. If those two don't settle it → **flag to Sheila**, then check Close outcomes, the calendar and the closer sheet.

Nero's `Needs confirmation` / `Provisional report` markers count as unresolved and are flagged.

## 10. Closer reporting and the backstop

- Closers must move the opportunity to **`No Show/Cancel`** or **`Reschedule Request`** in the Sales pipeline. This will be enforced. `No Show/Cancel` is one combined stage, so no-show vs. cancel is decided by timing (section 8).
- **Backstop check, 2 hours after each closer call ends:**
  1. **Showed = the prospect joined the Zoom.** Read `meeting.integrations` (`integration_name == "zoom"`) on the Close meeting. If anyone other than the closer and the closer's notetaker appears in `integration_data.participants`, the call happened. Zoom duration is reported as context only and never decides on its own: closers wait 10–16 minutes in the room when a prospect no-shows. On Oct 29, three EOD no-shows had 12–16 minutes of Zoom time.
  2. If there's no Zoom data, or the prospect didn't join: look for an inbound email or text asking to cancel or reschedule.
  3. If neither is found, and the closer hasn't marked the lead: flag it and add the lead to the specialist's smart view.

## 11. Systems

- **Queue:** Close smart views are the source of truth, one per workflow. Slack carries alerts.
- **Platform:** hybrid.
  - Zapier handles real-time triggers.
  - Code in this repo handles daily reconciliation and the payout report, with tests and an audit trail.
- **Bookings:** Calendly, mostly through `calendly.com/smb-st/emorg_startnow`. Calendly bookings sync to Close as meetings; a 45-minute duration identifies closer calls. Some meetings appear twice in Close, so the code dedupes them.
- **Close meeting fields:** `duration` is the scheduled length in seconds. `actual_duration` is Close's own call time and is often empty; it is not the Zoom time. Zoom data is under `integrations[].integration_data` (`duration` in minutes, `start_time`, `end_time`, `participants`).
- **Sales pipeline stages** (`pipe_6BtcTllrXJwFF7nSvcRrLu`): Discovery Call Scheduled, Next 7 Days, In Month Closing, Long Term w/ Intention, Long Term No Timeline, Long Term Farm, Split Pay/Deposit, Offer Not Presented, **Reschedule Request**, **No Show/Cancel**, WON, LOST.
- **Close guardrails:** never delete or merge anything. Every write needs Sheila's explicit approval of the exact change.

## 12. Open items

| # | Item | Owner |
|---|---|---|
| 1 | Cancellation recovery cadence | Sheila → Jay |
| 2 | How long no-show recovery runs before nurture | Sheila → Jay |
| 3 | Date the gate starts counting fully | Sheila, after he joins |
| 4 | Shift is 11am–8pm ET, so the "2–3 hours before" touch is impossible for ET calls before about 1pm. Proposal: those calls get the day-before touch plus the start of his shift. | Sheila to confirm |
| 5 | Closers must submit EODs through Nero only; plain-text EODs (Tyler, Oct 29) never reach the EOD Tracker | Sheila → closers |
| 6 | Slack corrections don't update the EOD Tracker row (VeJohn, Oct 29). Can Nero write corrections back? | Sheila → Nero's owner |

Full open-items list, including SOP-level items: see `SOP.md`.
