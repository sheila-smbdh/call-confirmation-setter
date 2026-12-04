"""Offline: build confirmation tracker rows (v2) from saved Calendly / Close / Slack / EOD files. No network.

v2 rules (Sheila, Nov 12):
- Gino's queue = #call-confirmation "NEW CALL BOOKED" alerts + Close confirmation smart views (lead status
  "Needs Confirmation" / "Needs Confirmation - Reschedule"). Calendly/Close only find what's missing; calls that
  never reached his queue are shown but don't count toward his gate.
- Welcome calls split into Overnight (booked outside his shift, due first thing next shift) and During shift.
- A booking whose invite was accepted before the welcome call was due needs no welcome call.
- Invite accepted/declined times come from the calendar response emails ("Accepted:" / "Declined:") synced to Close.

Rules from Gino's Nov 13 scorecard thread (Sheila, #cc-gino Nov 16: all 8 explanations accepted, keep doing it):
- Hung up or dropped before voicemail: if a no-answer dial is picked up and ends before a voicemail can be left
  (answered, no voicemail, under 30 seconds, or logged "No answer / hung up"), the voicemail step is excused like
  "No VM option". The double dial and the text are still required.
- The day-before checkpoint runs past 5:45: the calls he makes right before the 5:45 cancel, and a prospect calling him
  back, count. (To the end of his shift until Nov 20; since then to midnight MT, see below.) One voicemail anywhere in the checkpoint is enough; the
  last call right before the cancel needs no second voicemail.
- One shift, one checkpoint: when the welcome call falls on the day-before shift (e.g. booked overnight for the next
  day), the welcome call covers the day-before call. It is not scored twice.
- Spoke and confirmed by phone: if he talked to the prospect on the day before (to midnight MT since Nov 20) and logged the outcome
  "Conversation: Confirmed not Accepted" (or "Confirmed and Accepted"), no 5:45 cancel is needed.
- Any cancel on the day before after 5:45 counts as the 5:45 cancel, whoever Calendly names as the canceller (cancelling
  through the prospect's own link records the prospect's name).

Rules from Sheila's review of the Nov 16 scorecard and the Nov 18 sales leadership call:
- Welcome window = the whole day it's due (to midnight MT), not just his shift: he keeps working after 6pm MT, and a
  booking near the end of his shift can be called right after it (Richard Davidson, Nov 16). On time still means
  within 15 min of booking (or 30 min after shift start, overnight).
- Cancelled before he reached them: if the prospect cancelled the call or declined the invite before his first dial,
  and he logged Call Confirmation 8, no welcome call is needed (Edgar Parrado, Nov 16).
- From Nov 17 (Sheila, #cc-gino Nov 18, moved back a day from Nov 18): welcome calls (new and overnight bookings) need
  double dial + voicemail only, no text. Day-before calls still need the text.
- No 5:45 cancel for a next-day booking (Nov 18). Already the rule: a call booked for the next day is booked on the day
  before, and those were never cancelled (Nov 13). Calls booked 2+ days out still get the 5:45 cancel.

Rules from Sheila's review of the Nov 17 scorecard (#cc-gino, Nov 18):
- Confirmed by text counts for logging too: if the prospect texted that they'll attend ("accept", "I will be there")
  before or soon after he logged the invite accepted, the logging is valid, not an error (Elias Uddin, Franklin Steven).
- Before calling a logging error, read the texts between Gino and the prospect and his notes on the lead, not just the
  call transcript (Jigya Dhamija: tried to accept a few times, Calendly errored). The run records that in overrides.json.
- After a reschedule, the new booking is a new call: it needs its own welcome call (already how the tracker counts it).
- Didn't ring = no voicemail possible (Inderjeet Harika, Nov 17): a dial Close logs as busy/blocked/failed with 0 seconds
  (a straight disconnect) excuses the voicemail step, like "No VM option". The double dial is still required.
- Check his notes before calling a miss: every checkpoint carries Gino's call notes from its window, and the run reads
  his lead notes for every miss (runbook step 7c). Where a note explains a step he couldn't do and the Close activity
  backs it up, the run records it in miss_overrides.json and the item is not a miss; otherwise the note goes on the
  Reviews row for Sheila and Jay.

Rules from the Nov 18 SOP update (Sheila, approved in Claude Code Nov 19):
- Daily follow-up calls: a call booked 2+ days out (booked before the day before) whose invite still isn't accepted at
  the start of his shift gets one checkpoint per weekday after the welcome call and before the day before: double
  dial + voicemail, no text. Not due once the prospect accepted, confirmed by text, the closer or a setter confirmed,
  or the call was cancelled. Weekends have none. Scored from Nov 19 (FU_FROM); counts toward KPI 1 like the others.
  Stored per call as row["fu"], a list of {date, required, reason, counts, cp}; Reviews key <event>|followup-<date>.
- Booked the evening before the day before (e.g. Tue 10pm for a Thu call): booked 2+ days out, so his one call on the
  day-before shift needs the day-before text, and the 5:45 cancel still applies, even though the smart view shows it
  as an overnight booking (from Nov 19). A next-day booking (booked on the day before) needs no text and is never
  cancelled.

Sheila, Nov 24: confirmed by phone counts for logging. If the prospect verbally confirmed on the call (the call
transcript shows it), logging it accepted (field 1/3/9, status Confirmed) is valid even with no technical problem and
no text: "Valid (confirmed by phone)". He usually also logs the outcome "Confirmed not Accepted" or field 5 and leaves a
note; those point the run to the call, but the transcript is the proof. The run judges it in step 7 (overrides.json),
using row["transcript_calls"]. No transcript, or the prospect didn't clearly confirm: still a logging error to review.

Sheila, Nov 20: work Gino does after his shift still counts. Every checkpoint window runs to midnight MT of its day
(welcome, follow-up and now day-before calls, phone confirmations and the 5:45 cancel), not to 6pm MT.

Sheila, Dec 3: a prospect in contact with the closer needs nothing from Gino. If, from the booking on, the prospect
texted or emailed the call's closer or had a connected call with them (closer_contact.json, from closer_contact.py),
no welcome, follow-up or day-before call and no 5:45 cancel is required, and logging it Confirmed is valid. Contact any
time that day clears a call checkpoint; contact before 5:45 MT clears the cancel. The day-before call and the 5:45
cancel need recent contact: from two days before the day before (e.g. from Mon 00:00 ET for a Wed day-before). Logging Closer Confirmed still works
for contact Close can't see (the closer's own phone).

Sheila, Dec 3: a reschedule made while the lead was still in Needs Confirmation counts as in his queue ("Smart view
(rescheduled while in Needs Confirmation)"): the lead never left his smart view, so there's no new status change. A call
he had with the lead in the 30 minutes before the reschedule is its welcome call (he moved the call on the phone).
Reschedules made at or after the original call time (Call in Progress) or after he confirmed still aren't in his queue.

Usage: python3 -I build.py DATA_DIR TODAY(YYYY-MM-DD, ET run date) [preview]  -> DATA_DIR/calls_new.json
  preview: the afternoon pre-check (precheck/ROUTINE.md). Judges TODAY as of now, before its 5:45 MT cutoff, so Gino
  sees what is still open while he can fix it. Never used by the morning tracker run.
Only the calls in DATA_DIR/scope.json are built (scope.py picks the run window); merge.py combines them with the rows
already in the tracker.
"""
import json, sys, glob, os
from datetime import datetime, timedelta, timezone, date, time
from zoneinfo import ZoneInfo

D = sys.argv[1]
ET = ZoneInfo("America/New_York")
GINO = "user_7U4Qw9J25dXEBpvkRXkEJUswf2RLo646IuuPxybyuNo"
CF = "custom.cf_9T3J6wVqEN7pPSv3evMHFsBrcZBeTYksCqkgkPHBokX"
TODAY = date.fromisoformat(sys.argv[2])
DAYS = [date(2026, 11, 10) + timedelta(days=i) for i in range((TODAY - date(2026, 11, 10)).days + 1)]
NO_GATE_DB = {date(2026, 11, 10)}          # Jay: welcome calls only on day 1
START = datetime(2026, 11, 10, 1, 0, tzinfo=timezone.utc)   # Nov 9 8pm ET
LAST_SHIFT_END = datetime.now(timezone.utc)  # bookings after this run are picked up by the next run
NC = {"Needs Confirmation", "Needs Confirmation - Reschedule"}
FU_FROM = date(2026, 11, 19)      # daily follow-ups and the day-before text on such welcome calls (Sheila, Nov 19)
NO_TEXT_FROM = date(2026, 11, 17)   # welcome calls need no text from this day (Nov 18 call; Sheila moved it to Nov 17)

def p(s):
    if not s:
        return None
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)

et = lambda d, h, m=0: datetime.combine(d, time(h, m), ET)
shift_start = lambda d: et(d, 11)
shift_end = lambda d: et(d, 20)
cutoff = lambda d: et(d, 19, 45)
workday = lambda d: d.weekday() < 5
# Never judge a day before its 5:45 MT cutoff has passed (e.g. a run during Gino's shift): evaluate through yesterday.
PREVIEW = len(sys.argv) > 3 and sys.argv[3] == "preview"
if datetime.now(timezone.utc) < cutoff(TODAY) + timedelta(minutes=15) and not PREVIEW:
    DAYS = [d for d in DAYS if d < TODAY]
fmt = lambda t: t.astimezone(ET).strftime("%b %-d %-I:%M %p") if t else ""

def in_shift(t):
    d = t.astimezone(ET).date()
    return workday(d) and shift_start(d) <= t < shift_end(d)

def next_shift_start(t):
    d = t.astimezone(ET).date()
    if workday(d) and t < shift_start(d):
        return shift_start(d)
    d += timedelta(days=1)
    while not workday(d):
        d += timedelta(days=1)
    return shift_start(d)

# ---------------- load ----------------
users = {u["id"]: u for u in json.load(open(f"{D}/users.json"))["data"]}
by_email = {(u.get("email") or "").lower(): u for u in users.values()}
OUT = {"outcome_034XYnwGD1sz2iKRzZAeuk": "Conversation: set to closer", "outcome_034XYnwGIwjSI4Lv7KMPpM": "Conversation: set to self",
       "outcome_034XYnwGOoIokD2rjyIqSz": "Conversation: call back later", "outcome_034XYnwGUtrbIzKcoCmgNC": "No Answer – Left Voicemail",
       "outcome_034XYnwGbBHD0PSnnDgREb": "Call screener: got through", "outcome_034XYnwGh7qMgdHgAzsDew": "No Answer – Automated System",
       "outcome_034XYnwGn0yTNuY7U8Xpr7": "No answer / hung up", "outcome_034XYnwGtB7ZxIflobLBJE": "Disqualified",
       "outcome_034XYnwGz4hLfW6ZZPC3FR": "Do Not Contact", "outcome_034anX5E9WxBi38puNw899": "No Answer – No VM Option",
       "outcome_034vmKpaEpoHxzXjckNwnb": "Conversation: Confirmed and Accepted", "outcome_034vmKpaL514fI05EqyM28": "Conversation: Confirmed not Accepted"}
scope = json.load(open(f"{D}/scope.json"))
inv = {}
for l in open(f"{D}/cal_invitees.jsonl"):
    x = json.loads(l)
    inv.setdefault(x["event_uri"], []).append(x)
M = {}
for f in sorted(os.path.basename(x) for x in glob.glob(f"{D}/meet_*.json")):
    for m in json.load(open(f"{D}/{f}"))["data"]:
        M[m["id"]] = m
allcalls = list({c["id"]: c for f in sorted(glob.glob(f"{D}/g_call*.json")) for c in json.load(open(f))["data"]}.values())
calls = sorted([c for c in allcalls if c["direction"] == "outbound"], key=lambda c: c["date_created"])
inbound = [c for c in allcalls if c["direction"] == "inbound" and c.get("disposition") == "answered" and (c.get("duration") or 0) >= 45]
allsms = list({x["id"]: x for f in sorted(glob.glob(f"{D}/g_sms*.json")) for x in json.load(open(f))["data"]}.values())
sms = [s for s in allsms if s["direction"] == "outbound"]
fev = sorted({e["id"]: e for f in sorted(glob.glob(f"{D}/g_ev*.json")) for e in json.load(open(f))["data"] if CF in e["changed_fields"]}.values(), key=lambda e: e["date_updated"])
fval = lambda e: ((e.get("data") or {}).get(CF) or [""])[0]
eod = {}
for f in sorted(glob.glob(f"{D}/eod*.json")):
    eod.update(json.load(open(f)))
optional = lambda name: json.load(open(f"{D}/{name}")) if os.path.exists(f"{D}/{name}") else {}

def history(stem):
    """Records earlier runs saved to Supabase (call_confirm_raw_records rows: {payload: ...}) from DATA_DIR/<stem>*.json
    (paged: <stem>_0.json, <stem>_1000.json, ...), or [] if none were pulled."""
    out = []
    for f in sorted(glob.glob(f"{D}/{stem}*.json")):
        d = json.load(open(f))
        out += [r.get("payload") or {} for r in d] if isinstance(d, list) else []
    return out
lead_fix = optional("lead_fix.json")
overrides = optional("overrides.json")
miss_overrides = optional("miss_overrides.json")   # {"<event id>|welcome|daybefore|545|followup-<date>": "<verified reason>"} (step 7c)
text_conf = optional("text_confirms.json")   # prospects who confirmed by text (Sheila, Nov 13); see text_confirms.py
closer_cc = optional("closer_contact.json")   # prospects already talking with someone other than Gino (Dec 3); see closer_contact.py
alerts = [json.loads(l) for l in open(f"{D}/slack_alerts.jsonl")]
# Sheila, Dec 4: a run reads only the last 4 days of #call-confirmation, but it rebuilds calls booked up to 2+ weeks
# earlier, so older bookings lost their alert and showed "Not in his queue" (Daniel Day, Tim Canaley, Jack Hatem, Edmond
# Roohinian, Nov 22-28). Every alert earlier runs saved to Supabase is added back (runbook step 4: slack_alerts_prev_*.json).
_seen = {a.get("ts") for a in alerts}
for x in history("slack_alerts_prev_"):
    if x.get("ts") not in _seen and x.get("type"):
        alerts.append(x)
        _seen.add(x.get("ts"))
booked_alerts = [a for a in alerts if a["type"] == "NEW CALL BOOKED"]
for a in booked_alerts:
    a["t"] = datetime.strptime(a["posted_at_et"], "%Y-%m-%d %H:%M").replace(tzinfo=ET)
alert_leads = {a["lead_id"] for a in booked_alerts}
# Sheila, Dec 4: the nightly run's own "RESCHEDULED CALL" alert (runbook step 7d), posted on the morning of the day before
# a call the closer moved 2+ days out. From then on the call is in his queue for the day-before call and the 5:45 cancel.
moved_alerts = [a for a in alerts if a["type"] == "RESCHEDULED CALL" and a.get("lead_id")]
for a in moved_alerts:
    a["t"] = datetime.strptime(a["posted_at_et"], "%Y-%m-%d %H:%M").replace(tzinfo=ET)
lsc = {}
for f in sorted(glob.glob(f"{D}/lsc_*.json")):
    for x in json.load(open(f))["data"]:
        lsc[x["id"]] = x
# Sheila, Dec 4: status changes earlier runs saved (runbook step 6: prev_lsc_*.json). When a duplicate lead the booking Zap
# created is merged into an older lead, Close drops the duplicate's history, including its move to Needs Confirmation
# (Jack Hatem, Edmond Roohinian, Nov 22-28); the saved copy still shows it.
for x in history("prev_lsc_"):
    if x.get("id") and x.get("lead_id") and x["id"] not in lsc:
        lsc[x["id"]] = x
status_changes = {}
for x in lsc.values():
    status_changes.setdefault(x["lead_id"], []).append((p(x["date_created"]), x.get("old_status_label"), x.get("new_status_label"), x.get("user_id")))
for v in status_changes.values():
    v.sort(key=lambda r: r[0])
resp = {}
for f in sorted(glob.glob(f"{D}/acc_*.json")):
    for x in json.load(open(f))["data"]:
        s = (x.get("subject") or "").lower()
        k = "D" if s.startswith("declined") else ("T" if s.startswith("tentatively") else "A")
        resp.setdefault(x["lead_id"], []).append((p(x["date_created"]), k))
for v in resp.values():
    v.sort()
gino_leads = {c["lead_id"] for c in calls} | {s["lead_id"] for s in sms}

BOTS = ("notetaker", "read.ai", "fireflies", "otter", "fathom", "tldv", "fyxer", " bot", "'s cal", "recorder", "assistant", "meeting note")
staff = {f"{(u.get('first_name') or '').strip()} {(u.get('last_name') or '').strip()}".lower() for u in users.values()} | {"owen james henderson", "vejohn c heinemann"}
STAFF_DOM = ("smbdealhunter.xyz", "smbdealhunter.com", "dylanhelen.com")

def zoom(m):
    z = [i for i in (m.get("integrations") or []) if i.get("integration_name") == "zoom"]
    if not z:
        return None
    parts = z[0].get("integration_data", {}).get("participants") or []
    if not parts:
        return "Zoom never started"
    for x in parts:
        n = (x.get("name") or "").strip()
        if n and not any(b in n.lower() for b in BOTS) and n.lower() not in staff:
            return "Showed (Zoom)"
    return "No-show (Zoom)"

def status_at(lead, t):
    ch = status_changes.get(lead, [])
    before = [c for c in ch if c[0] <= t]
    if before:
        return before[-1][2], before[-1][3]
    after = [c for c in ch if c[0] > t]
    return (after[0][1], None) if after else (None, None)

def accepted_by(lead, t, lo):
    """True/False from the last calendar response between lo and t; None if none."""
    rs = [k for (ts, k) in resp.get(lead, []) if lo <= ts <= t]
    return None if not rs else rs[-1] == "A"

def first_accept(lead, lo, hi):
    return next((ts for ts, k in resp.get(lead, []) if lo <= ts <= hi and k == "A"), None)

def gino_claims(lead, lo, hi):
    """Times Gino recorded the invite as accepted: field 1/3/9, outcome Confirmed and Accepted, status -> Confirmed."""
    out = []
    for e in fev:
        if e["lead_id"] == lead and lo <= p(e["date_updated"]) <= hi and fval(e).startswith(("1.", "3.", "9.")):
            out.append((p(e["date_updated"]), "field " + fval(e)[:2]))
    for c in calls:
        if c["lead_id"] == lead and lo <= p(c["date_created"]) <= hi and OUT.get(c.get("outcome_id")) == "Conversation: Confirmed and Accepted":
            out.append((p(c["date_created"]), "outcome"))
    for ts, old, new, uid in status_changes.get(lead, []):
        if uid == GINO and new == "Confirmed" and lo <= ts <= hi:
            out.append((ts, "status Confirmed"))
    return sorted(out)

def is_vm(c):
    return OUT.get(c.get("outcome_id")) == "No Answer – Left Voicemail" or c.get("disposition") == "vm-left" or bool(c.get("voicemail_url"))

def vm_likely(c):
    """Sheila, Nov 27 (#cc-gino, Nov 25 card #7 and #9): an answered call of 30-44 seconds with no outcome logged is
    almost always Gino speaking a voicemail onto an answering machine (Close can't tell it apart). It counts as the
    voicemail step, labelled "Voicemail likely (no outcome logged)". He should log "No Answer – Left Voicemail"."""
    return (c.get("disposition") == "answered" and not c.get("outcome_id") and not is_vm(c)
            and 30 <= (c.get("duration") or 0) < 45)

def is_hangup(c):
    """Picked up and ended before a voicemail could be left: answered, no voicemail, not a conversation, and either
    under 30 seconds or logged 'No answer / hung up'."""
    if c.get("disposition") != "answered" or is_vm(c) or is_conn(c):
        return False
    return (c.get("duration") or 0) < 30 or OUT.get(c.get("outcome_id")) == "No answer / hung up"

def phone_confirmed(lead, lo, hi):
    """Sheila, Nov 16: he spoke to the prospect and they confirmed by phone (outcome 'Confirmed not Accepted' or
    'Confirmed and Accepted' on any call he made or took between lo and hi). Returns the time, or None."""
    ok = ("Conversation: Confirmed not Accepted", "Conversation: Confirmed and Accepted")
    ts = [p(c["date_created"]) for c in allcalls
          if c["lead_id"] == lead and lo <= p(c["date_created"]) < hi and OUT.get(c.get("outcome_id")) in ok]
    return min(ts) if ts else None

def no_ring(c):
    """Nov 18 (Inderjeet Harika): the dial never rang (busy/blocked/failed, 0 seconds), so no voicemail could be left."""
    return (c.get("disposition") in ("busy", "blocked", "error") or c.get("status") in ("busy", "failed")) \
        and not (c.get("duration") or 0)

def is_conn(c):
    o = OUT.get(c.get("outcome_id"), "")
    if o.startswith("Conversation") or o == "Call screener: got through":
        return True
    return not o and c.get("disposition") == "answered" and (c.get("duration") or 0) >= 45 and not is_vm(c)

def checkpoint(lead, lo, hi, due, need_text=True):
    cs = [c for c in calls if c["lead_id"] == lead and lo <= p(c["date_created"]) < hi]
    sent = [s for s in sms if s["lead_id"] == lead and lo <= p(s["date_created"]) < hi and s["status"] in ("sent", "delivered")]
    cb = [c for c in inbound if c["lead_id"] == lead and lo <= p(c["date_created"]) < hi]
    r = dict(dials=len(cs), first_dial=p(cs[0]["date_created"]) if cs else None, touched=bool(cs))
    r["connected"] = any(is_conn(c) for c in cs) or bool(cb)
    first_conn = bool(cs) and is_conn(cs[0])
    dd = any(p(b["date_created"]) - p(a["date_created"]) <= timedelta(minutes=3) for a, b in zip(cs, cs[1:]))
    r["double_dial"] = "N/A (answered first dial)" if first_conn else ("Yes" if dd else ("No" if cs else ""))
    r["voicemail"] = any(is_vm(c) for c in cs)
    r["text"] = bool(sent)
    # Can't-do exceptions: no voicemail box (or full) logged as the "No VM Option" outcome; a text Close couldn't send.
    vm_x = not r["voicemail"] and any(OUT.get(c.get("outcome_id")) == "No Answer – No VM Option" for c in cs)
    # Sheila, Nov 16: the prospect picked up and hung up, or the call dropped, before a voicemail could be left.
    vm_h = not r["voicemail"] and not vm_x and any(is_hangup(c) for c in cs)
    vm_r = not r["voicemail"] and not vm_x and not vm_h and any(no_ring(c) for c in cs)
    vm_l = not r["voicemail"] and not vm_x and not vm_h and not vm_r and any(vm_likely(c) for c in cs)
    r["notes"] = "; ".join(" ".join(c["note"].split())[:120] for c in cs if (c.get("note") or "").strip())
    tx_x = not r["text"] and any(s["lead_id"] == lead and lo <= p(s["date_created"]) < hi and s["status"] in ("error", "failed", "undelivered")
                                 for s in allsms)
    if not cs:
        r["finished"], r["dropoff"] = False, "Not touched"
    elif r["connected"]:
        r["finished"], r["dropoff"] = True, ""
    else:
        miss = [n for n, ok in (("double dial", dd), ("voicemail", r["voicemail"] or vm_x or vm_h or vm_r or vm_l),
                                ("text", r["text"] or tx_x or not need_text)) if not ok]
        r["finished"], r["dropoff"] = not miss, ("Missing " + ", ".join(miss)) if miss else ""
    if vm_x:
        r["voicemail"] = "No VM option"
    elif vm_h:
        r["voicemail"] = "Hung up before voicemail"
    elif vm_r:
        r["voicemail"] = "Didn't ring (busy / straight disconnect)"
    elif vm_l:
        r["voicemail"] = "Voicemail likely (no outcome logged)"
    if tx_x:
        r["text"] = "Text failed to send"
    elif not need_text and not r["text"]:
        r["text"] = "Not required (welcome call, from Nov 17)"
    r["on_time"] = bool(cs) and r["first_dial"] <= due
    return r

def other_confirmed(lead, t):
    """SOP (Nov 13): the closer or a setter already confirmed the call, so Gino doesn't call. True if he logged
    Closer Confirmed or Setter Confirmed on the lead at or before t."""
    return any(e["lead_id"] == lead and p(e["date_updated"]) <= t
               and fval(e).lower().startswith(("closer confirmed", "setter confirmed")) for e in fev)

def closer_contact(lead, closer_uid, lo, hi):
    """Sheila, Dec 3: the prospect is in contact with the closer (texted or emailed the closer, or a connected call with
    the closer) between lo and hi, so Gino doesn't need to reach out. Returns that first contact, or None."""
    return next((e for e in closer_cc.get(lead) or [] if closer_uid and e["user_id"] == closer_uid
                 and lo <= p(e["at"]) <= hi), None)

cc_label = lambda e: f'prospect {e["how"]} {e["who"]} ({fmt(p(e["at"]))}' + (f': "{e["what"][:50]}")' if e["what"] else ")")

def queue_check(lead, t):
    """Was this call in Gino's day-before / 5:45 view at time t? Returns (counts, label)."""
    st, uid = status_at(lead, t)
    gino_acc = any(e["lead_id"] == lead and p(e["date_updated"]) <= t and fval(e).startswith(("1.", "3.", "9.")) for e in fev)
    if st in NC and not gino_acc:
        return True, "In his smart view"
    if (st == "Confirmed" and uid == GINO) or gino_acc:
        cl = gino_claims(lead, t - timedelta(days=14), t)
        if cl and accepted_by(lead, cl[0][0] + timedelta(minutes=15), cl[0][0] - timedelta(days=14)) is True:
            return False, "Not in his queue: he correctly logged it accepted, the prospect declined later"
        return True, "Out of his view because he logged it accepted when it wasn't"
    if any(a["lead_id"] == lead and t - timedelta(days=2) <= a["t"] <= t for a in moved_alerts):
        return True, "Day-before alert in #call-confirmation (call the closer moved)"
    return False, f"Not in his queue (lead status: {st or 'unknown'})"

# ---------------- rows ----------------
rows = []
for ev in scope:
    i = (inv.get(ev["uri"]) or [{}])[0]
    s, booked = p(ev["start"]), p(ev["created"])
    cands = {}
    for mid, lid, st, title in ev["close"]:
        cands.setdefault(lid, mid)
    email = (i.get("email") or "").lower()
    mail_alert = [a for a in booked_alerts if (a.get("lead_email") or "").lower() == email]
    by_mail = [l for l, mid in cands.items() if email and any((a_.get("email") or "").lower() == email for a_ in (M.get(mid) or {}).get("attendees") or [])]
    # Sheila, Dec 4: this booking's own "NEW CALL BOOKED" alert (same email or lead, posted 15 min before to 3 hours after
    # the booking). Its lead is the one the Zap moved to Needs Confirmation, so it decides between duplicate leads (Daniel
    # Day vs his wife's lead; Tim Canaley's two leads), and its lead id may be a duplicate merged away since.
    bk_alerts = [a for a in booked_alerts if p(ev["created"]) - timedelta(minutes=15) <= a["t"] <= p(ev["created"]) + timedelta(hours=3)
                 and (a["lead_id"] in cands or (email and (a.get("lead_email") or "").lower() == email))]
    bk_leads = {a["lead_id"] for a in bk_alerts if a.get("lead_id")}
    lead = (lead_fix.get(ev["uri"])
            or next((l for l in by_mail if l in bk_leads), None)
            or next((l for l in cands if l in bk_leads), None)
            or (by_mail[0] if len(by_mail) == 1 else None)
            or next((l for l in by_mail if l in alert_leads), None)
            or next((l for l in cands if l in alert_leads), None)
            or (next(iter(cands)) if len(cands) == 1 else None)
            or next((l for l in cands if l in gino_leads), None)
            or (mail_alert[0]["lead_id"] if mail_alert else None)
            or next((m["lead_id"] for m in sorted(M.values(), key=lambda m: m.get("date_created") or "", reverse=True)
                     if email and any((a_.get("email") or "").lower() == email for a_ in m.get("attendees") or [])), None))
    meet = M.get(cands.get(lead)) if lead in cands else None
    host = by_email.get(ev["host"], {})
    closer = f"{host.get('first_name', '')} {host.get('last_name', '')}".strip() or ev["host"]
    tz = i.get("timezone") or ""
    cancel_at = p(ev["canceled_at"]) if ev["status"] == "canceled" else None
    resched = bool(i.get("rescheduled"))
    att = [a for a in ((meet or {}).get("attendees") or []) if not (a.get("email") or "").lower().endswith(STAFF_DOM)]
    acc_now = any(a.get("status") == "yes" for a in att) if att else None
    declined_now = any(a.get("status") == "no" for a in att) if att else None
    cd = s.astimezone(ET).date()
    alive_until = cancel_at or s
    lo_resp = booked - timedelta(minutes=1)
    rs_window = [(ts, k) for ts, k in resp.get(lead, []) if lo_resp <= ts <= s]
    row = dict(event=ev["uri"].rsplit("/", 1)[-1], lead_id=lead or "", lead_name=(i.get("name") or "").strip(), email=email,
               closer=closer, call_date=cd.isoformat(), call_et=s.astimezone(ET).strftime("%-I:%M %p"),
               call_local=(s.astimezone(ZoneInfo(tz)).strftime("%-I:%M %p ") + s.astimezone(ZoneInfo(tz)).tzname()) if tz else "",
               lead_tz=tz, booked_date=booked.astimezone(ET).date().isoformat(), booked_et=booked.astimezone(ET).strftime("%-I:%M %p"),
               booking_type="During shift" if in_shift(booked) else "Overnight",
               calendly_status=("Rescheduled" if resched else "Cancelled") if ev["status"] == "canceled" else "Active",
               cancelled_at_et=cancel_at.astimezone(ET).strftime("%Y-%m-%d %-I:%M %p") if cancel_at else "",
               cancelled_by=(ev.get("canceled_by") or "") if cancel_at else "",
               invite_now={True: "Accepted", False: ("Declined" if declined_now else "Not accepted"), None: "No Close meeting"}[acc_now],
               accepted_at=fmt(first_accept(lead, lo_resp, s)),
               declined_at=fmt(next((ts for ts, k in rs_window if k == "D"), None)))

    # ---- queue (Slack alert / smart view status) for the booking ----
    win_lo, win_hi = booked - timedelta(minutes=15), booked + timedelta(hours=3)
    in_slack = bool(bk_alerts) or any(win_lo <= a["t"] <= win_hi and a["lead_id"] == lead for a in booked_alerts)
    # Dec 4: the move to Needs Confirmation may be on a duplicate of this lead (the alert's lead, or another lead with
    # this booking on it), including one merged away since. Any of them counts.
    aliases = {lead} | bk_leads | set(by_mail)
    in_view = any(win_lo <= ts <= win_hi and new in NC for l_ in aliases if l_ for ts, old, new, uid in status_changes.get(l_, []))
    row["queue"] = "Slack + smart view" if in_slack and in_view else ("Slack only" if in_slack else ("Smart view only" if in_view else "Not in his queue"))
    if bk_leads - {lead}:
        row["alert_lead"] = sorted(bk_leads - {lead})[0]
    # Sheila, Dec 3: a reschedule made while the lead was still in Needs Confirmation stayed in his smart view. Its
    # status didn't change, so there is no new status change to find; credit it to him. Calls moved at or after the
    # original call time (status Call in Progress) or after he confirmed (status Confirmed) still aren't in his queue.
    resched_nc = bool(lead and i.get("old_invitee") and not in_slack and not in_view and status_at(lead, booked)[0] in NC)
    if resched_nc:
        row["queue"] = "Smart view (rescheduled while in Needs Confirmation)"
    # Sheila, Dec 4: Gino moved the call himself while on the phone with the prospect (Amrish Patel, Nov 20: the prospect
    # called him back, asked for Sunday, and he rescheduled it 3 minutes later, after he had already confirmed the old
    # time). The new call was in his hands, so it's in his queue, and that call is its welcome call (30-minute lookback).
    elif lead and i.get("old_invitee") and row["queue"] == "Not in his queue" and any(
            c["lead_id"] == lead and booked - timedelta(minutes=30) <= p(c["date_created"]) <= booked
            and (is_conn(c) or (c["direction"] == "inbound" and c.get("disposition") == "answered" and (c.get("duration") or 0) >= 45))
            for c in allcalls):
        row["queue"] = "Rescheduled by Gino on the phone with the prospect"
        resched_nc = True
    # Sheila, Dec 4: a call the closer moved got the nightly run's day-before alert (runbook step 7d): in his queue from
    # then on (day-before call and 5:45 cancel); no welcome or follow-up calls before it.
    mv = [a for a in moved_alerts if a["lead_id"] in aliases and booked <= a["t"] < s]
    if row["queue"] == "Not in his queue" and mv:
        row["queue"] = "Slack (day-before alert, call the closer moved)"
        row["moved_alert_at"] = fmt(min(a["t"] for a in mv))
    # Sheila, Dec 4: why a call didn't reach his queue, for the management card. A call the closer moved (a Calendly
    # reschedule) stays with the closer when the new time is the same or next day, or the prospect accepted the new
    # invite before the day before, or it was cancelled by then. Moved 2+ days out and not accepted = it should reach
    # Gino (Jennifer Johnson, Grant Webster, DeShawn White, Jason Spencer, Nov 22-28) until the Zap sends these to his
    # queue. Any other call missing from his queue is a new booking with no alert or status: a gap upstream of him.
    if row["queue"] == "Not in his queue":
        dbs = shift_start(cd - timedelta(days=1))
        acc_db = first_accept(lead, booked - timedelta(minutes=1), dbs) if lead else None
        if not i.get("old_invitee"):
            row["nq_kind"], row["nq_reason"] = "gap", "New booking with no Slack alert or Needs Confirmation"
        elif booked >= et(cd - timedelta(days=1), 0):
            row["nq_kind"], row["nq_reason"] = "closer", "Closer moved it to the same or next day"
        elif acc_db:
            row["nq_kind"], row["nq_reason"] = "closer", f"Closer moved it; prospect accepted the new invite ({fmt(acc_db)})"
        elif cancel_at and cancel_at < dbs:
            row["nq_kind"], row["nq_reason"] = "closer", "Closer moved it; cancelled before the day before"
        else:
            row["nq_kind"], row["nq_reason"] = "gino", "Closer moved it 2+ days out and the new invite wasn't accepted: should reach Gino"

    # ---- welcome call ----
    row["w"] = None
    if booked < START:
        row["w_required"], row["w_reason"] = "No", "Booked before his first shift"
    elif booked >= LAST_SHIFT_END:
        row["w_required"], row["w_reason"] = "No", "Booked after the last shift tracked so far"
    else:
        if row["booking_type"] == "During shift":
            due, base = booked + timedelta(minutes=15), booked
        else:
            base = next_shift_start(booked)
            due = base + timedelta(minutes=30)
        row["w_due"] = due
        # Sheila, Nov 18: look at the whole day it's due (to midnight MT), not just his shift. He keeps working after
        # 6pm MT (Richard Davidson, Nov 16: booked 7:53pm ET, dialed and confirmed 8:01pm ET, was shown never dialed).
        due_day = due.astimezone(ET).date()
        hi = min(alive_until, et(due_day + timedelta(days=1), 2))
        # Nov 19: booked 2+ days out but first called on the day before (booked the evening before it): this one call
        # is the day-before call, so it needs the text. A next-day booking (booked on the day before) doesn't.
        two_plus = booked < et(cd - timedelta(days=1), 0)
        row["w_daybefore_text"] = due_day >= FU_FROM and due_day == cd - timedelta(days=1) and two_plus
        # Dec 3: when he moved the call himself on his welcome call (Videsh Ramdass, Nov 20: on the phone 5 min before the
        # reschedule), that call is the welcome call, so look back 30 minutes before a reschedule made in Needs Confirmation.
        cp = checkpoint(lead, booked - timedelta(minutes=30) if resched_nc else booked, hi, due,
                        need_text=due_day < NO_TEXT_FROM or row["w_daybefore_text"])
        # Sheila, Nov 18: the prospect cancelled or declined before he reached them, and he logged 8 (Edgar Parrado).
        f8 = next((p(e["date_updated"]) for e in fev if e["lead_id"] == lead and p(e["date_updated"]) >= booked
                   and fval(e).startswith("8.")), None)
        gone = min([t for t in (cancel_at, next((ts for ts, k in rs_window if k == "D"), None)) if t], default=None)
        acc_t = first_accept(lead, lo_resp, s)
        claims = gino_claims(lead, booked, hi)
        if due.astimezone(ET).date() not in DAYS:
            row["w_required"], row["w_reason"] = "No", "Not due yet"
        elif alive_until <= base:
            row["w_required"], row["w_reason"] = "No", "Call or cancel happened before his shift"
        elif f8 and gone and (not cp["first_dial"] or gone <= cp["first_dial"]):
            row["w_required"], row["w_reason"] = "No", f"Prospect cancelled or declined ({fmt(gone)}) before he reached them; he logged 8"
        elif acc_t and acc_t <= due and (not cp["first_dial"] or acc_t <= cp["first_dial"]):
            row["w_required"], row["w_reason"] = "Accepted at booking", "Invite accepted before the welcome call was due"
        elif (not rs_window and acc_now and claims and not cp["touched"]
              and any(c[1] == "status Confirmed" for c in claims)):
            row["w_required"], row["w_reason"] = "Accepted at booking", "Marked Confirmed by Gino, calendar shows accepted (time not recorded)"
        elif other_confirmed(lead, hi):
            row["w_required"], row["w_reason"] = "No", "Closer or setter already confirmed it (he logged Closer/Setter Confirmed)"
        elif closer_contact(lead, ev.get("uid"), booked, hi):
            row["w_required"], row["w_reason"] = "No", "In contact with the closer: " + cc_label(closer_contact(lead, ev.get("uid"), booked, hi))
        elif row["queue"] == "Not in his queue":
            row["w_required"], row["w_reason"] = "Not in his queue", "No Slack alert and never reached a confirmation smart view"
        elif row.get("moved_alert_at"):
            row["w_required"], row["w_reason"] = "No", "Closer moved it; reached his queue on the day before (day-before alert)"
        else:
            row["w_required"] = "Yes"
            row["w_reason"] = "During shift: booking + 15 min" if row["booking_type"] == "During shift" else "Overnight: next shift start + 30 min"
        if row["w_required"] == "Yes":
            row["w"] = cp
            # Nov 18: a dial before the clock starts (an overnight booking called after hours, before his next shift)
            # is speed 0, not negative minutes. Negative values pulled Nov 17's overnight average to -211.
            row["w_speed_min"] = max(0, round((cp["first_dial"] - base).total_seconds() / 60)) if cp["first_dial"] else None

    # ---- day-before call ----
    db = cd - timedelta(days=1)     # SOP (Nov 13): Friday covers Saturday calls only; Sunday and Monday calls get none
    row["db_date"] = db.isoformat()
    row["db"] = None
    def need(t, cc_until=None, cc_from=None):
        if str(overrides.get(lead, "")).startswith("Valid"):
            return "No", "Confirmed by phone; invite couldn't be accepted (valid exception)"
        if other_confirmed(lead, t):
            return "No", "Closer or setter already confirmed it (he logged Closer/Setter Confirmed)"
        # Sheila, Dec 3: the prospect is talking with the closer, so Gino doesn't reach out. For a call checkpoint, contact
        # any time that day counts (cc_until = the end of its window); for the 5:45 cancel, contact before 5:45. The
        # day-before call and the 5:45 cancel need recent contact (cc_from: within the 2 days before the day before), so a
        # prospect who replied once at booking and then went quiet still gets them.
        e = closer_contact(lead, ev.get("uid"), max(booked, cc_from or booked), cc_until or t)
        if e:
            return "No", "In contact with the closer: " + cc_label(e)
        tc = text_conf.get(lead)
        if tc and p(tc["at"]) <= t:
            return "No", f'Confirmed by text before then ("{tc.get("text", "")[:60]}")'
        a = accepted_by(lead, t, lo_resp)
        if a is True:
            return "No", "Invite already accepted"
        if a is None and acc_now:
            return "Can't tell", "Accepted now, no calendar response email to show when"
        return "Yes", "Invite not accepted"
    if not workday(db):
        row["db_required"] = row["r_required"] = "No"
        row["db_reason"] = row["r_reason"] = "No shift the day before (weekend): no day-before call or 5:45 cancel"
    elif db not in DAYS:
        row["db_required"] = row["r_required"] = "No"
        row["db_reason"] = row["r_reason"] = "Day before is outside the days tracked so far"
    else:
        if booked >= shift_start(db):
            row["db_required"], row["db_reason"] = "No", "Booked on the day before: welcome call covers it"
        elif (booked if in_shift(booked) else next_shift_start(booked)).astimezone(ET).date() >= db:
            # Nov 16: booked overnight, so the welcome call is due on the day-before shift. One checkpoint, not two.
            row["db_required"], row["db_reason"] = "No", "Welcome call is on the day-before shift: it covers the day-before call"
        elif cancel_at and cancel_at < shift_start(db):
            row["db_required"], row["db_reason"] = "No", "Cancelled or rescheduled before the day before"
        else:
            row["db_required"], row["db_reason"] = need(shift_start(db), min(et(db + timedelta(days=1), 2), alive_until),
                                                        et(db - timedelta(days=2), 0))
            if row["db_required"] == "Yes":
                ok, lab = queue_check(lead, shift_start(db))
                if not ok:
                    row["db_required"], row["db_reason"] = "Not in his queue", lab
                elif lab != "In his smart view":
                    row["db_reason"] = "Invite not accepted. " + lab
        if row["db_required"] in ("Yes", "Can't tell"):
            # Nov 16: his last calls before the 5:45 cancel and a call back from the prospect count. Sheila, Nov 20: and
            # anything he does after his shift, to midnight MT, like the welcome call (work after 6pm MT isn't dismissed).
            row["db"] = checkpoint(lead, et(db, 0), min(et(db + timedelta(days=1), 2), alive_until), cutoff(db))
        # ---- 5:45 resolution ----
        if booked >= cutoff(db):
            row["r_required"], row["r_reason"] = "No", "Booked after 5:45 MT"
        elif booked >= et(db, 0):
            # Sheila, #cc-gino Nov 12 (confirmed Nov 13): never cancel a booking made that same day. Sales leadership,
            # Nov 18: a next-day booking is never cancelled. That is the same set: a call booked for the next day is
            # booked on the day before. Calls booked 2+ days out still get the 5:45 cancel.
            row["r_required"], row["r_reason"] = "No", "Next-day booking (booked the day before): never cancelled"
            if cancel_at and cancel_at.astimezone(ET).date() == db and "gino" in (ev.get("canceled_by") or "").lower():
                row["r_result"] = "Cancelled by Gino, but next-day bookings are never cancelled"
        elif cancel_at and cancel_at < cutoff(db):
            row["r_required"], row["r_reason"] = "No", "Cancelled or rescheduled before 5:45 MT"
        else:
            row["r_required"], row["r_reason"] = need(cutoff(db), cc_from=et(db - timedelta(days=2), 0))
            pc = phone_confirmed(lead, et(db, 0), et(db + timedelta(days=1), 2)) if row["r_required"] == "Yes" else None
            if pc:
                row["r_required"], row["r_reason"] = "No", f"Spoke and confirmed by phone on the day before ({fmt(pc)}), per Sheila Nov 16"
            if row["r_required"] == "Yes":
                row["r_reason"] = "Not accepted at 5:45 MT"
                ok, lab = queue_check(lead, cutoff(db))
                if not ok:
                    row["r_required"], row["r_reason"] = "Not in his queue", lab
        if row["r_required"] in ("Yes", "Can't tell"):
            by_gino = bool(cancel_at) and "gino" in (ev.get("canceled_by") or "").lower()
            field6 = any(e["lead_id"] == lead and fval(e).startswith("6.") for e in fev)
            # Nov 16: any cancel on the day before counts (Calendly names the prospect when he cancels through their link),
            # to midnight MT (Nov 20)
            if cancel_at and et(db, 0) <= cancel_at < et(db + timedelta(days=1), 2):
                row["r_result"] = "Cancelled"
            elif cancel_at and cancel_at.astimezone(ET).date() == cd and (by_gino or field6):
                row["r_result"] = "Cancelled on the day of the call"
            else:
                row["r_result"] = "Not cancelled"
    row["db_counts"] = "Yes" if row["db_required"] == "Yes" and db not in NO_GATE_DB else "No"
    row["r_counts"] = "Yes" if row["r_required"] == "Yes" and db not in NO_GATE_DB else "No"

    # ---- daily follow-up calls (Nov 19): booked 2+ days out, invite not accepted, weekdays between welcome and day-before
    row["fu"] = []
    # Only judge days inside the activity this run pulled (Gino's calls and texts since T-4); merge.py keeps the
    # results of older days from earlier runs.
    row["window_from"] = (TODAY - timedelta(days=4)).isoformat()
    row["fu_from"] = max(FU_FROM.isoformat(), row["window_from"])
    if booked >= START and booked < et(db, 0):
        first = (booked if in_shift(booked) else next_shift_start(booked)).astimezone(ET).date()
        d = first + timedelta(days=1)
        while d < cd:
            if workday(d) and not (d == db) and d.isoformat() >= row["fu_from"] and d in DAYS:
                f = dict(date=d.isoformat(), cp=None, counts="No")
                if cancel_at and cancel_at < shift_start(d):
                    f["required"], f["reason"] = "No", "Cancelled or rescheduled before that day"
                else:
                    f["required"], f["reason"] = need(shift_start(d), min(alive_until, et(d + timedelta(days=1), 2)))
                    if f["required"] == "Yes":
                        ok, lab = queue_check(lead, shift_start(d))
                        if not ok:
                            f["required"], f["reason"] = "Not in his queue", lab
                        elif lab != "In his smart view":
                            f["reason"] = "Invite not accepted. " + lab
                if f["required"] == "Yes":
                    hi_f = min(alive_until, et(d + timedelta(days=1), 2))
                    c_ = checkpoint(lead, et(d, 0), hi_f, shift_end(d), need_text=False)
                    if cancel_at and cancel_at < et(d + timedelta(days=1), 2) and not c_["touched"]:
                        f["required"], f["reason"] = "No", f"Cancelled ({fmt(cancel_at)}) before he called that day"
                    else:
                        if c_["text"] == "Not required (welcome call, from Nov 17)":
                            c_["text"] = "Not required (follow-up call)"
                        f["cp"], f["counts"] = c_, "Yes"
                row["fu"].append(f)
            d += timedelta(days=1)

    # ---- Gino's logging ----
    fv = [e for e in fev if e["lead_id"] == lead]
    row["last_field"] = fval(fv[-1]) if fv else ""
    lc = [OUT.get(c.get("outcome_id"), "") for c in calls if c["lead_id"] == lead and c.get("outcome_id")]
    row["last_outcome"] = lc[-1] if lc else ""
    gst = [(ts, new) for ts, old, new, uid in status_changes.get(lead, []) if uid == GINO]
    row["gino_status"] = f"{gst[-1][1]} ({fmt(gst[-1][0])})" if gst else ""
    claims = gino_claims(lead, booked, LAST_SHIFT_END + timedelta(days=1))
    row["check"] = ""
    if claims and ev["status"] != "canceled":
        tc = claims[0][0]
        a = accepted_by(lead, tc + timedelta(minutes=15), lo_resp)
        no_call = not any(c["lead_id"] == lead and booked <= p(c["date_created"]) <= tc + timedelta(minutes=5) for c in calls)
        if a is True:
            row["check"] = ("Verified: marked Confirmed without a call; invite was already accepted" if no_call
                            else "Verified: invite accepted when he logged it")
        elif str(overrides.get(lead, "")).startswith("Valid"):
            row["check"] = overrides[lead]
        elif text_conf.get(lead) and p(text_conf[lead]["at"]) <= tc + timedelta(hours=12):
            # Sheila, Nov 18: the prospect's text saying they'll attend makes it confirmed from his point of view.
            row["check"] = f'Valid (confirmed by text): "{text_conf[lead].get("text", "")[:60]}" ({fmt(p(text_conf[lead]["at"]))})'
        elif closer_contact(lead, ev.get("uid"), booked, tc + timedelta(hours=12)):
            # Sheila, Dec 3: the prospect was talking with the closer (e.g. told the closer "Yes I got it"), so marking
            # it Confirmed is fine (Ethan Menkin, Nov 24 #7).
            row["check"] = "Valid (in contact with the closer): " + cc_label(closer_contact(lead, ev.get("uid"), booked, tc + timedelta(hours=12)))
        elif lead in overrides:
            row["check"] = overrides[lead]
        elif a is None and acc_now:
            row["check"] = "Verified: calendar shows accepted (no response email to time it)"
        else:
            row["check"] = "Logging error: invite not accepted when he logged it (check the call transcript)"
            # Sheila, Nov 24: a prospect who verbally confirmed on the call makes it valid (no tech issue needed), once
            # the transcript shows it. These are the calls the run reads (runbook step 7): his connected calls on the
            # lead from booking to 12 hours after he logged it, and whether he logged "Confirmed not Accepted".
            tcs = [c for c in allcalls if c["lead_id"] == lead and booked <= p(c["date_created"]) <= tc + timedelta(hours=12)
                   and is_conn(c)]
            row["transcript_calls"] = [c["id"] for c in tcs]
            row["phone_outcome"] = any(OUT.get(c.get("outcome_id")) == "Conversation: Confirmed not Accepted" for c in tcs) \
                or any(e["lead_id"] == lead and fval(e).startswith("5.") for e in fev)
        later_d = [ts for ts, k in rs_window if k == "D" and ts > tc]
        if later_d:
            row["check"] += f". Prospect later declined the invite ({fmt(later_d[0])})"
    # ---- did the call happen ----
    if cd > DAYS[-1] or s > datetime.now(timezone.utc):
        row["happened"], row["happened_src"] = "Upcoming", ""
    elif cancel_at and cancel_at < s:
        row["happened"], row["happened_src"] = ("Rescheduled" if resched else "Cancelled"), "Calendly"
    elif f"{cd}|{lead}" in eod:
        row["happened"], row["happened_src"] = eod[f"{cd}|{lead}"][0], "#closer-eod"
    elif meet and zoom(meet):
        row["happened"], row["happened_src"] = zoom(meet), "Close (Zoom)"
    else:
        row["happened"], row["happened_src"] = "Unknown", "Ask Sheila"
    # Step 7c: a miss Gino's note explains and Close backs up (run's judgment, recorded with its evidence).
    for kind, cpk in (("welcome", "w"), ("daybefore", "db")):
        why = miss_overrides.get(f"{row['event']}|{kind}")
        if why and row.get(cpk) and not row[cpk]["finished"]:
            row[cpk].update(finished=True, dropoff="", excused=why)
    for f in row["fu"]:
        why = miss_overrides.get(f"{row['event']}|followup-{f['date']}")
        if why and f.get("cp") and not f["cp"]["finished"]:
            f["cp"].update(finished=True, dropoff="", excused=why)
    why = miss_overrides.get(f"{row['event']}|545")
    if why and row.get("r_required") == "Yes" and row.get("r_result") != "Cancelled":
        row["r_required"], row["r_reason"], row["r_counts"] = "No", f"Excused from his note: {why}", "No"
    rows.append(row)

json.dump(rows, open(f"{D}/calls_new.json", "w"), default=str, indent=1)
print(len(rows), "rows")
