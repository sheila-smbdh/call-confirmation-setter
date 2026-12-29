"""Lost closer calls, counted from call-reviewer (Sheila, Dec 29, 2026). No network.

Why: the weekly card showed 0 cancels for Dec 13-26. It counted a lost call only when the lead landed in a Close
recovery status, and by that status. Many cancels never get one, and Gino's 5:45 cancels were set to "No Show -
Recovery". Rules (Sheila, Dec 29):
- call-reviewer (eod.calls, DIR/cr_calls.json) is the first source for what was lost and why. The Close recovery status
  is the second check: it decides only when call-reviewer has no result for the call.
- Only first-time 45-minute discovery calls with a closer count, however they were booked: direct, setter-to-closer (S2C),
  O2C or a closer's own link. Setter calls, follow-ups, closers' 15 and 30-minute links and leads who already had a held
  closer call never count, also when Close put the lead in recovery for one.
- Cancel = cancelled before the call, whoever cancelled (his 5:45 cancels included, whatever status he set).
  No-show = the call time came and the lead didn't join.
  Reschedule request = the lead asked for a new time and hasn't rebooked, before the call or after missing it, by the
  time of the run (the closer's form says Reschedule Request, or Close shows Reschedule Request - Recovery).
- A call whose lead never landed in recovery and has another closer call after it was lost isn't counted: it was moved or
  rebooked without him. One person counts once a day, also when Close has them as two leads.
- A lost call that never reached recovery gets a cause (why_not, Sheila, Dec 29), so it's clear whose step was missed.
- Counted by the day of the call (US Eastern). reached = the lead landed in a recovery status, so Gino could see it.
"""
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
NO_SHOW, CANCEL, RESCHED = "No-show", "Cancel", "Reschedule request"
GONE = ("canceled", "declined-by-org", "declined-by-lead")   # how Close stores a cancelled meeting
SRC = {"direct": "direct", "setter_s2c": "s2c", "setter_o2c": "o2c", "closer_link": "closer_link"}


def _t(s):
    s = str(s).replace(" ", "T").replace("Z", "+00:00")
    d = datetime.fromisoformat(s + ":00" if re.search(r"[+-]\d\d$", s) and "T" in s else s)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


_name = lambda s: re.sub(r"[^a-z]", "", (s or "").lower())
_day = lambda t: t.astimezone(ET).date()


def _kind(c):
    o = c.get("outcome") or ""
    return CANCEL if o.startswith("cancel") else NO_SHOW if o == "no_show" else RESCHED if o.startswith("resched") else None


def _lost_at(c):
    """When the call was lost: the day in call-reviewer's reason ("canceled 2026-12-21 10:43"), else the call time."""
    m = re.search(r"cancel+ed[^;]*?(\d{4}-\d\d-\d\d) (\d\d):(\d\d)", c.get("why") or "")
    at = datetime.fromisoformat(f"{m[1]}T{m[2]}:{m[3]}").replace(tzinfo=ET) if m else c["_t"]
    return min(at, c["_t"])


# Why a lost call never reached Gino's recovery list, and whose step it was. Checked on every lost closer call from Nov 29
# to Dec 26: a No Show or Reschedule Request form moved the lead about 24 hours later 169 of 170 times; no cancel was
# moved by the automation unless the closer's form said something else.
CAUSES = {"cancel_noform": "setup", "cancel_form": "setup", "auto_missed": "setup", "no_form": "closer", "sales_form": "closer",
          "gino": "gino", "dnc": "none", "pending": "none"}


def why_not(kind, start, lost, forms, lead, now):
    """kind: No-show, Cancel or Reschedule request. forms: the lead's Discovery Call forms [{at, out}]. lead: the lead now
    {status, cc}. now: the time of the run."""
    if (lead.get("status") or "").startswith("DNC"):
        return "dnc"
    out = [f for f in sorted(forms, key=lambda f: f["at"])
           if f.get("out") and lost - timedelta(hours=24) <= _t(f["at"]) <= start + timedelta(days=5)]
    f = out[-1] if out else None
    if f and f["out"] in ("No Show", "Reschedule Request"):
        return "pending" if now - _t(f["at"]) < timedelta(hours=26) else "auto_missed"
    if f and f["out"] != "Cancel":
        return "sales_form"
    if kind != NO_SHOW and any(str(x).startswith("7.") for x in lead.get("cc") or []):
        return "gino"                      # he logged "7. Wants a new time" and the lead stayed out of recovery
    if f:
        return "cancel_form"
    if kind == CANCEL:
        return "cancel_noform"
    return "pending" if now - start < timedelta(hours=26) else "no_form"


def _first_time(c, held, usual):
    """A first-time 45-minute discovery call with a closer. held: the person already had a closer call. usual: the
    usual length per booking link, for calls whose length is gone from Close."""
    if c.get("call_type") != "close" or held:
        return False
    ev = c.get("booking_event") or ""
    # the discovery links are 45-minute bookings, also when the closer shortened the meeting later
    return ev.startswith("Discovery Call with SMB Deal Hunter Pro") or (c.get("duration_s") or usual.get(ev)) == 2700


def lost_calls(cr, rows, lsc, forms=None, leads=None, now=None):
    """cr: call-reviewer rows (the list in cr_calls.json). rows: recovery rows (recovery.py). lsc: Close lead status
    changes (rec_lsc). forms, leads: cr_forms.json and cr_leads.json (None = not read: no causes). now: the run's time. -> one dict per lost closer call, with the ids of its recovery rows."""
    seen, calls = set(), []
    for c in cr:
        if not c.get("starts_at"):
            continue
        k = (c.get("lead_id"), str(c["starts_at"]))
        # setter calls stay in, whatever their outcome, so a lead in recovery after one isn't counted as a closer call
        if (c.get("outcome") or c.get("call_type") == "set") and k not in seen:
            seen.add(k)
            calls.append(dict(c, _t=_t(c["starts_at"]), _rows=[]))
    by_lead, by_name = {}, {}
    for c in calls:
        by_lead.setdefault(c.get("lead_id"), []).append(c)
        if _name(c.get("prospect")):
            by_name.setdefault(_name(c["prospect"]), []).append(c)

    lens = {}
    for c in calls:
        if c.get("duration_s"):
            lens.setdefault(c.get("booking_event") or "", Counter())[c["duration_s"]] += 1
    usual = {k: v.most_common(1)[0][0] for k, v in lens.items() if k}
    # by person, not lead: with duplicate leads, only one of them may carry the earlier closer call
    past = lambda lead, name: [x for x in by_lead.get(lead, []) + by_name.get(_name(name), []) if x.get("call_type") != "set"]
    held = lambda lead, name, t: any((x["_t"] < t and x.get("outcome") == "showed") or
                                     (x["_t"] <= t and (x.get("held_before") or x.get("call_type") == "follow_up"))
                                     for x in past(lead, name))
    for c in calls:
        c["_first"] = _first_time(c, held(c.get("lead_id"), c.get("prospect"), c["_t"]), usual)

    # 1. tie each recovery row to the call it's about: same start time, else the nearest call around the day it landed
    alone = []
    for r in rows:
        if "backlog" in r["type"]:
            continue
        land = _t(r["start"])
        near = lambda cs: [c for c in cs if -8 <= (_day(c["_t"]) - _day(land)).days <= 4]
        cs = near(by_lead.get(r["lead_id"], [])) or near(by_name.get(_name(r.get("lead_name")), []))
        exact = [c for c in cs if r.get("orig_call") and abs((c["_t"] - _t(r["orig_call"])).total_seconds()) < 60]
        # a first-time closer call that wasn't held, then any first-time one, then follow-ups and setter calls
        rank = lambda c: (not c["_first"], c.get("outcome") == "showed", abs((c["_t"] - land).total_seconds()))
        best = (sorted(exact, key=rank) or sorted(cs, key=rank) or [None])[0]
        if best:
            best["_rows"].append(r)
        else:
            alone.append(r)

    asks = {}
    for x in lsc:
        if x.get("new_status_label") == "Reschedule Request - Recovery":
            asks.setdefault(x["lead_id"], []).append(_t(x["date_created"]))

    # 2. the lost calls
    by_form, by_info = {}, {x["lead_id"]: x for x in leads or []}
    for f in forms or []:
        by_form.setdefault(f["lead_id"], []).append(f)
    out = []
    for c in calls:
        kind, rs = _kind(c), c["_rows"]
        basis = "call-reviewer"
        if not c["_first"] or c["outcome"] == "showed":
            continue
        if not kind:                       # open or unresolved in call-reviewer: Close's status decides, if there is one
            if not rs:
                continue
            kind, basis = rs[-1]["type"].split(" (")[0], "Close (no result in call-reviewer yet)"
        lost, why = _lost_at(c), c.get("why") or ""
        if not rs and re.search(r"follow.?up", c.get("prospect") or "", re.I):
            continue                       # a follow-up or internal meeting booked outside the discovery links
        # the person's other closer calls: call-reviewer (same lead or same name) and, for calls still to come, Close
        same = [x for x in by_lead.get(c.get("lead_id"), []) + by_name.get(_name(c.get("prospect")), [])
                if x is not c and x["_t"] != c["_t"] and x.get("call_type") != "set"]
        others = [(x["_t"], (x["outcome"] or "").startswith("cancel")) for x in same]
        others += [(_t(m["at"]), m.get("status") in GONE) for m in c.get("other_calls") or [] if _t(m["at"]) != c["_t"]]
        if not rs and (any(t > c["_t"] or (t > lost and not gone) for t, gone in others)
                       or "booked again" in why or "moved to" in why):
            continue                       # moved or rebooked without going through recovery
        nxt = min((t for t, _ in others if t > c["_t"]), default=None)
        asked = c.get("form_outcome") == "Reschedule Request" or any(r["type"].startswith("Reschedule") for r in rs) or any(
            lost - timedelta(days=1) <= t < min(nxt or lost + timedelta(days=21), lost + timedelta(days=21))
            for t in asks.get(c.get("lead_id"), []))
        out.append(dict(day=_day(c["_t"]).isoformat(), starts_at=c["_t"].isoformat(), lead_id=c.get("lead_id"),
                        name=c.get("prospect") or (rs[0].get("lead_name") if rs else ""), closer=c.get("closer"),
                        kind=RESCHED if asked else kind, first_kind=kind, source=SRC.get(c.get("source"), "unknown"), reached=bool(rs), rows=[r["id"] for r in rs],
                        close_type=rs[-1]["type"].split(" (")[0] if rs else None, basis=basis, why=(c.get("why") or "")[:160],
                        cause=None if rs or forms is None or leads is None else
                        why_not(kind, c["_t"], lost, by_form.get(c.get("lead_id"), []), by_info.get(c.get("lead_id"), {}),
                                now or datetime.now(timezone.utc))))
    # 3. in recovery in Close with no call in call-reviewer: Close's status decides
    # (only when Close has a 45-minute closer call behind it; without one it was a setter call, or no call at all)
    for r in alone:
        if not r.get("orig_call") or abs((_day(_t(r["orig_call"])) - _day(_t(r["start"]))).days) > 14:
            continue
        t = _t(r["orig_call"])
        if held(r["lead_id"], r.get("lead_name"), t):
            continue                       # they already had a closer call: a follow-up
        k = r["type"].split(" (")[0]
        out.append(dict(day=_day(t).isoformat(), starts_at=t.isoformat(), lead_id=r["lead_id"], name=r.get("lead_name"),
                        closer=r.get("advisor"), kind=k, first_kind=k, source="unknown", reached=True,
                        rows=[r["id"]], close_type=k, basis="Close (call not in call-reviewer)", why="", cause=None))
    # 4. one person, one lost call a day (duplicate leads, two bookings): keep the last, with every recovery row
    keep = {}
    for x in sorted(out, key=lambda x: (x["starts_at"], x["name"] or "")):
        k = (x["day"], _name(x["name"]) or x["lead_id"])
        if k in keep:
            old = keep.pop(k)
            x = dict(x if x["reached"] or not old["reached"] else old, rows=old["rows"] + x["rows"])
        keep[k] = x
    return list(keep.values())
