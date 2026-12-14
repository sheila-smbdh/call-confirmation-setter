# Morning scorecard: Gino's daily card in #cc-gino

Runs Monday to Friday at 6:41am ET as a scheduled session. It reads what this morning's tracker run (5:41am ET) saved in Supabase,
draws one PNG and posts it to #cc-gino (`C0CG28G7TQT`), tagging Gino. He replies in the post's thread with why for each
numbered item, so Sheila and Jay have his side before they decide the Reviews tab.

- Tuesday to Friday: the card covers the day before.
- Monday: the card covers Friday, plus one "Weekend (not scored)" line for Saturday and Sunday.
- Saturday and Sunday: nothing is sent.
- A day Gino took off: nothing is sent for it (Sheila, Dec 3). He logs time off in #sales-time-off (`C0BNBF35K7D`); the
  morning tracker run saves those days, and every miss on them is excused on the Reviews tab. If the scored day is a
  Monday he was off, Tuesday's run sends nothing; if Friday was his day off, Monday's run sends nothing.

## What this run may and may not do (Sheila's standing approval, Nov 13, 2026)

May, without asking:
- Read Supabase setter-data `call_confirm_*` tables through `https://suoblmuvrmyfmuvlhqce.supabase.co/rest/v1/...`
  (GET only, inline curl).
- Post one message per run to #cc-gino (`C0CG28G7TQT`): the scorecard PNG with the comment in `message.txt`.
  It goes out as Jay (Sheila, Dec 3, 2026), through Composio's Slack connection for Jay; see step 4.
- If the data is stale or a step fails: one Slack DM to Sheila (`U0BM6J8KM32`) saying what went wrong.

Must not:
- Write to Supabase, Close, Calendly, the tracker sheet or anything else.
- Post anything else to Slack, reply in threads, or message anyone else (as Jay or as Sheila).
- Commit anything. The working files contain lead names: keep them in `scorecard/data/` (gitignored).

Follow `/root/.claude/CLAUDE.md`. Supabase calls are inline curl only, never from a script.

## Steps

`TODAY` = today's date in US Eastern (YYYY-MM-DD). `DIR=scorecard/data/$TODAY`.

1. **Plan**: `python3 -I scorecard/plan.py $TODAY $DIR`.
   - If it prints `SKIP`, stop. Post nothing.
   - Otherwise it prints eight lines (nine on Mondays), `<file> <url>`. For each, run `curl -s "<url>" -o $DIR/<file>`, copying the URL
     exactly (one request per command; Sheila's Supabase rule). `rec_days.json` and `rec_weeks.json` are call recovery, from Nov 24;
     `rec_shows.json` (Dec 14) is the recovered calls that showed on the scored day (and the weekend on Mondays);
     `days_off.json` (Dec 3) is the scored day if Gino took it off; on Mondays `cc_week.json` (last, Dec 3) is last week's
     call confirmation summary, which the nightly tracker run saves every night (source `confirm_week`). Each file must be a JSON list; if one holds an
     error object instead, treat it as a failed step (step 5).
2. **Build**: `python3 -I scorecard/build_card.py $DIR`.
   - `OK ...`: carry on.
   - `SKIP: Gino took <day> off ...` (Dec 3): post nothing, DM no one, and finish with that line.
   - `STALE ...`: this morning's tracker run didn't finish (or is still running). Post nothing to #cc-gino. DM Sheila one line:
     "Gino's scorecard wasn't sent: <the STALE line>. Check this morning's tracker run." Then stop.
3. **Render**: `node scorecard/render.js $DIR` -> `$DIR/scorecard.png`. Look at it once (two sections, Sheila, Dec 10):
   - Title date is the scored day; the "X of 7 hit" pill counts call confirmation only.
   - **Top section, Call confirmation ("Your KPIs")**: seven tiles; on Mondays the "Last week's call confirmation" box
     (worked vs not worked, the not-worked reasons as bullets, and the five outcomes adding up to worked); the
     "Reply with why" list, whose count matches `to_explain` from step 2 (call confirmation items only); on Mondays
     the weekend line.
   - **Bottom section, Call recovery ("Bonus · not a KPI", smaller, no reply needed)**: the scored day as one row,
     lost calls (no-shows, cancels, reschedule requests as bullets) -> you worked (that day's lost calls vs older lost
     calls + backlog) -> rebooked -> showed = bonus; a "Your steps" row; a "To tighten up" bullet list of his recovery
     items (not numbered, he doesn't explain them); on Mondays two lines for last week's recovery funnels.
4. **Post** (once only), **as Jay** (Sheila, Dec 3, 2026). The card goes out from Jay DeCristofaro's Slack
   (`U06Q63DTS13`) through Composio's Slack connection (`COMPOSIO_PROXY_EXECUTE`, `toolkit_slug` `slack`; Jay's account
   is the default Slack account there), never through the Slack connector, which posts as Sheila.
   - First read the last few messages in `C0CG28G7TQT` (`slack_read_channel`); if a scorecard for this day is already
     there (whoever posted it), stop, so nothing posts twice.
   - Check the account: `POST /auth.test` must return `user_id` `U06Q63DTS13`.
   - `POST /files.getUploadURLExternal` with query parameters `filename=gino-scorecard-<day>.png` and
     `length=<the file's size in bytes>` (`stat -c %s $DIR/scorecard.png`). Keep `upload_url` and `file_id`.
   - `URL='<the exact upload_url>' && curl -sS -X POST "$URL" -H "Content-Type: image/png" --data-binary @$DIR/scorecard.png`
   - `POST /files.completeUploadExternal` with body
     `{"files": [{"id": "<file_id>", "title": "Gino's call confirmation scorecard for <day>"}], "channel_id": "C0CG28G7TQT", "initial_comment": "<the exact contents of $DIR/message.txt>"}`
     (it tags Gino as `<@U0CFPJZQHGQ>`).
   - **Fallback to Sheila's account**: if `auth.test` doesn't return `U06Q63DTS13`, or Composio fails at any point,
     read `C0CG28G7TQT` again and, only if the card isn't there, post it through the Slack connector instead:
     `slack_get_file_upload_url` (same filename, `content_length` = the size, alt text "Gino's call confirmation
     scorecard for <day>"), the same curl to that URL, then `slack_complete_file_upload` with `channel_id`
     `C0CG28G7TQT` and `initial_comment` = the exact contents of `message.txt`. Then DM Sheila one line: "Gino's
     scorecard went out from your account because posting as Jay failed: <why>."
5. **If anything fails** before the post: post nothing to #cc-gino, DM Sheila one line saying which step failed and
   why. If the upload fails partway, read the channel before retrying.
6. **Finish** with one line: what was posted (day, targets hit, items to explain) or why nothing was.

## Recovered shows in the text (Sheila, Dec 14)

Under the summary, `message.txt` lists each recovered call that showed on the scored day (on Mondays, Friday and the
weekend), numbered S1, S2 ..., with the day the new call was held, the closer, how the tracker knows it was a show
(e.g. "Zain's recording: 2 speakers, 37 min") and a "Close profile" link to the lead. A call is listed only once its
new date has come and gone and it showed, never on the day it was rebooked. Sheila and Jay click in to check each
one and reply in the thread ("S2 not a show", "S1 showed", "S2 not his recovery" when it wasn't Gino's doing); the
next morning's tracker run saves their word and takes the $50 off a call that no longer counts (tracker/RUNBOOK.md
step 4b). Post the text exactly as build_card.py wrote it.

## How decisions get back to the tracker

The comment (`message.txt`) lists the numbered items as text under the image. Gino explains by number around noon
ET; Sheila and Jay decide each item in the same thread ("3, 5 excused - reason" / "7 miss", or free text). The next
morning's tracker run reads the thread and fills the Reviews tab (H-J) for them, so they only open the tracker for
the weekly approval on Tuesdays (Sheila, Nov 18).

## How the card is counted

See the docstring at the top of `scorecard/build_card.py`. In short, a miss is an open row on the tracker's Reviews
tab for that day, so the card and the tracker always agree. Rows Sheila or Jay already marked Excused (for example,
approved in #cc-gino) leave the card. The Monday "Last week's call confirmation" box (Sheila, Dec 3) shows the weekly summary the nightly tracker run saves
in Supabase (`confirm_week`, one record per Monday-to-Sunday week, saved even when no Monday card goes out). It counts
every call scheduled that week from the tracker's call rows: how many reached his queue, how many he worked (called, voicemail or text), and where each worked lead ended
up (confirmed, he cancelled at 5:45, they cancelled, no response but no 5:45 cancel was allowed, or a missed cancel).
It's information only: the gate and KPIs stay on the Management tab. Call recovery (Nov 24) comes from the recovery_day records the morning run saves
in Supabase (`tracker/pipeline/recovery.py`): it's information only, never part of the "X of 7 hit" pill or the bonus.
