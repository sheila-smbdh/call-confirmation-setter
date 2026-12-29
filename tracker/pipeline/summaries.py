"""Shared: the call confirmation and call recovery summaries, for any date range.

Used by the nightly run (supa.py saves the weekly summaries in Supabase, recovery.py the weekly recovery funnels) and
by the monthly management card (weekly/build.py --month, Sheila, Dec 4), which rebuilds a month from the per-call
rows already stored in Supabase (call_confirm_calls, call_confirm_reviews, recovery_row records). One copy of the
rules, so the week and the month always count the same way.
"""
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")


# ---------------- call confirmation (Sheila, Dec 3) ----------------
# Worked = he called, left a voicemail or texted on any checkpoint (welcome, follow-up, day-before). Each worked lead
# counts once, in the first outcome that fits, in this order: he cancelled at 5:45; confirmed (accepted, or confirmed
# by phone, text, the closer or a setter); they cancelled, declined or rescheduled; not cancelled when the 5:45 cancel
# was due (a miss); else no response, and the call was kept because no 5:45 cancel was allowed (next-day booking,
# Sunday or Monday call, booked after 5:45).
def cc_touched(r):
    # Dec 3: a dial the tracker credited from Close outside the run's activity window (build.py step 7c, e.g. "Welcome
    # call made before this run's activity window (Close: Gino double dial ...)") counts as worked too.
    cps = [r.get("w"), r.get("db")] + [f.get("cp") for f in (r.get("fu") or [])]
    return any(c and (c.get("touched") or c.get("text") is True or "dial" in (c.get("excused") or "")) for c in cps)


def cc_review(r, dec):
    """Sheila, Dec 3: where a lead he was due to call but never reached ends up on the Reviews tab. Looks at the lead's
    call confirmation misses (welcome, follow-up, day-before, 5:45; not logging errors). missed = any "Counts as a
    miss"; else pending = any still blank, or none on Reviews yet; else excused (e.g. the closer was already in contact)."""
    ds = [d for k, d in dec.items() if k.startswith(r["event"] + "|")]
    if any(d == "Counts as a miss" for d in ds):
        return "missed"
    if not ds or any(d not in ("Excused", "Counts as a miss") for d in ds):
        return "pending"
    return "excused"


def cc_outcome(r):
    why = " ".join(r.get(k) or "" for k in ("w_reason", "db_reason", "r_reason"))
    if (r.get("r_result") or "").startswith("Cancelled"):
        return "you_cancelled"
    if r.get("invite_now") == "Accepted" or "onfirmed" in why or "In contact with the closer" in why:
        return "confirmed"
    if r.get("calendly_status") in ("Cancelled", "Rescheduled") or r.get("invite_now") == "Declined":
        return "they_cancelled"
    if r.get("r_result") == "Not cancelled":
        return "missed_cancel"
    return "no_response_kept"


def cc_summary(rs, dec):
    """rs: the tracker's merged call rows scheduled in the period. dec: {review_key: decision} for the Reviews misses."""
    inq = [r for r in rs if r.get("queue") != "Not in his queue"]
    worked = [r for r in inq if cc_touched(r)]
    rest = [r for r in inq if not cc_touched(r)]
    out = dict.fromkeys(("confirmed", "you_cancelled", "they_cancelled", "no_response_kept", "missed_cancel"), 0)
    for r in worked:
        out[cc_outcome(r)] += 1
    acc = sum(r.get("w_required") == "Accepted at booking" for r in rest)
    late_rs = [r for r in rest if r.get("w_required") == "Yes"]
    nr = dict.fromkeys(("excused", "missed", "pending"), 0)
    for r in late_rs:
        nr[cc_review(r, dec)] += 1
    # Sheila, Dec 4: why the calls that didn't reach his queue didn't (build.py nq_kind): the closer moved it and owns it,
    # the closer moved it 2+ days out and it should have reached Gino, or a new booking with no alert or status.
    nq = [r for r in rs if r.get("queue") == "Not in his queue"]
    nqk = lambda k: sum((r.get("nq_kind") or "gap") == k for r in nq)
    return {"not_in_queue_closer": nqk("closer"), "not_in_queue_gino": nqk("gino"), "not_in_queue_gap": nqk("gap"),
            "scheduled": len(rs), "in_queue": len(inq), "worked": len(worked), "not_worked": len(rest),
            "accepted_at_booking": acc, "before_shift": len(rest) - acc - len(late_rs), "not_reached": len(late_rs),
            "not_reached_excused": nr["excused"], "not_reached_missed": nr["missed"], "not_reached_pending": nr["pending"],
            "outcomes": out}


# ---------------- call recovery funnels (Sheila, Nov 24) ----------------
# "new": calls lost in the period (not backlog). "older": earlier lost calls and backlog leads he worked in the period.
# Showed counts in the period the rebooked call is held, so showed (new + older) x $50 = that period's bonus.
# Still ahead = credited rebooks whose new call hasn't happened yet; they are part of "rebooked".
def _p(s):
    d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def in_shift(t, off=()):
    """His shift: weekdays 11am-8pm ET (9am-6pm MT). off: days he took off (YYYY-MM-DD, #sales-time-off; Sheila, Dec 8),
    which aren't shift days."""
    d = t.astimezone(ET)
    return d.weekday() < 5 and 11 <= d.hour < 20 and d.date().isoformat() not in off


def stl(r, off=None):
    """Sheila, Dec 4: speed to lead for a lost call he worked, as (minutes, landed in shift), else None. The clock starts
    when the lead lands in a recovery status, which is when it shows in his smart view and Slack (about 24 hours after the
    lost call), and stops at his first call. Backlog leads never landed in his queue, so they have none. Worked out from
    the row's start and first_attempt, so rows saved before Dec 4 get it too.
    Sheila, Dec 8: a lead that lands on a day he took off didn't land in his shift. recovery.py passes off (his days off)
    and saves the result on the row; without off, the saved result is used, so the monthly card counts the same way."""
    if not r.get("first_attempt") or "backlog" in r["type"]:
        return None
    if off is None and r.get("stl_minutes") is not None and "stl_in_shift" in r:
        return r["stl_minutes"], r["stl_in_shift"]
    s = _p(r["start"])
    return round((_p(r["first_attempt"]) - s).total_seconds() / 60), in_shift(s, off or ())


def rec_funnels(rows, lo, hi, lost=None):
    """rows: recovery rows (recovery.py, or recovery_row payloads from Supabase). lo, hi: first and last day (dates).
    lost: the lost closer calls (lost.py; Sheila, Dec 29), counted by the day of the call. None = call-reviewer couldn't
    be read: count the leads that landed in a Close recovery status instead, and say so on the card (source "close")."""
    def inwk(s_):
        if not s_:
            return False
        if "T" in str(s_):
            return lo <= _p(s_).astimezone(ET).date() <= hi
        return lo.isoformat() <= str(s_) <= hi.isoformat()
    if lost is None:
        new = [r for r in rows if "backlog" not in r["type"] and inwk(r["start"])]
        calls = [dict(kind=r["type"].split(" (")[0], reached=True) for r in new]
    else:
        calls = [x for x in lost if inwk(x["day"])]
        ids = {i for x in calls for i in x["rows"]}
        new = [r for r in rows if r["id"] in ids]
    new_ids = {r["id"] for r in new}
    older = [r for r in rows if r["id"] not in new_ids and (any(x.get("dials") and inwk(x["date"]) for x in r.get("days") or [])
                                                            or inwk(r.get("rebooked_at")) or inwk(r.get("show_date")))]

    def fn(rs, first=True):
        out = dict(worked=sum(1 for r in rs if r.get("first_attempt")) if first else
                   sum(1 for r in rs if any(x.get("dials") and inwk(x["date"]) for x in r.get("days") or [])),
                   rebooked=sum(1 for r in rs if r.get("booked_by") == "Gino" and (first or inwk(r.get("rebooked_at")))),
                   showed=sum(1 for r in rs if r.get("bonus") and inwk(r.get("show_date"))),
                   ahead=sum(1 for r in rs if r.get("credit") == "Yes" and r.get("result") == "Upcoming"))
        if first:
            # split by type for the Monday card (Sheila, Nov 30). "Cancel" includes his 5:45 cancels.
            kind = lambda k: sum(1 for x in calls if x["kind"].startswith(k))
            out.update(lost=len(calls), no_show=kind("No-show"), cancel=kind("Cancel"), resched=kind("Reschedule"),
                       source="close" if lost is None else "call-reviewer")
            if lost is not None:
                out["reached"] = sum(1 for x in calls if x["reached"])
                out["never_reached"] = len(calls) - out["reached"]
                # Sheila, Dec 29: why they never reached his list (lost.py CAUSES). None = the forms couldn't be read
                miss = [x.get("cause") for x in calls if not x["reached"]]
                out["causes"] = {k: miss.count(k) for k in sorted(set(miss))} if all(miss) else None
            # Sheila, Dec 4: median speed to lead for the lost calls he worked, landed in shift vs outside it
            for k, shift in (("in", True), ("out", False)):
                ms = sorted(x[0] for x in map(stl, rs) if x and x[1] == shift)
                out[f"stl_{k}_n"] = len(ms)
                out[f"stl_{k}_median"] = (ms[len(ms) // 2] if len(ms) % 2 else round((ms[len(ms) // 2 - 1] + ms[len(ms) // 2]) / 2)) if ms else None
        return out
    res = dict(new=fn(new), older=fn(older, False), bonus=sum(r.get("bonus") or 0 for r in rows if inwk(r.get("show_date"))))
    if lost is not None:
        res["lost_calls"] = calls      # the calls behind the number; the monthly card counts its month from these
    return res
