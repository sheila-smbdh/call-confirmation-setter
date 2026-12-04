"""Offline: rebuild past calls from the history saved in Supabase, to correct rows no nightly run rebuilds any more.
No network. Added Dec 4, 2026 (Sheila: fix the tracker's "didn't reach his queue" bugs).

The nightly run only rebuilds calls from 3 days ago to 14 days ahead; older rows keep what an earlier run decided. When
a rule or a bug fix changes how "In his queue" is worked out, this replays build.py over the saved raw records for
every past call, and writes tracker/pipeline/row_fixes.json: for each row whose queue (or welcome call) changes, what
the row shows now ("was") and the corrected fields ("set"). merge.py applies a fix while the row still shows "was".

Usage:
  1. Pull the history (one curl per page, see the runbook's Supabase rules) into DUMP_DIR as <source>.<offset>.json:
     call_confirm_raw_records?source=eq.<source>&select=record_id,lead_id,payload&order=record_id&limit=1000&offset=<k>
     for the sources close_call, close_sms, close_event, close_meeting, close_status_change, close_calendar_response,
     calendly_event, calendly_invitee, slack_call_confirmation, closer_contact, text_confirmation, judgment_override;
     and call_confirm_calls?select=event_uri,lead_id,lead_name,row&limit=1000&offset=<k> as calls.<offset>.json.
     Close users: curl .../api/v1/user/?_limit=200 -o DUMP_DIR/users.json
  2. python3 -I backfill.py prepare DUMP_DIR WORK_DIR FROM TO     (bookings created FROM..TO, YYYY-MM-DD)
  3. python3 -I build.py WORK_DIR TO
  4. python3 -I backfill.py diff DUMP_DIR WORK_DIR                -> prints the changes, writes row_fixes.json
"""
import json, sys, glob, os
from datetime import datetime, timedelta, timezone

GINO = "user_7U4Qw9J25dXEBpvkRXkEJUswf2RLo646IuuPxybyuNo"
KPI_FROM = "2026-11-23"     # the KPIs count from the week of Nov 23 (DECISIONS 0.3)
HERE = os.path.dirname(os.path.abspath(__file__))
p = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def rows(dump, source):
    out = []
    for f in sorted(glob.glob(f"{dump}/{source}.*.json")):
        d = json.load(open(f))
        out += d if isinstance(d, list) else []
    return out


def prepare(dump, work, lo, hi):
    os.makedirs(work, exist_ok=True)
    pl = lambda s: [r["payload"] for r in rows(dump, s)]
    json.dump(json.load(open(f"{dump}/users.json")), open(f"{work}/users.json", "w"))
    meets = pl("close_meeting")
    json.dump({"data": meets}, open(f"{work}/meet_all.json", "w"))
    json.dump({"data": [c for c in pl("close_call") if c.get("user_id") == GINO]}, open(f"{work}/g_call_all.json", "w"))
    json.dump({"data": [s for s in pl("close_sms") if s.get("user_id") == GINO]}, open(f"{work}/g_sms_all.json", "w"))
    json.dump({"data": [e for e in pl("close_event") if e.get("changed_fields") is not None]}, open(f"{work}/g_ev_all.json", "w"))
    json.dump({"data": pl("close_status_change")}, open(f"{work}/lsc_all.json", "w"))
    json.dump({"data": pl("close_calendar_response")}, open(f"{work}/acc_all.json", "w"))
    with open(f"{work}/cal_invitees.jsonl", "w") as fh:
        for x in pl("calendly_invitee"):
            fh.write(json.dumps(x) + "\n")
    with open(f"{work}/slack_alerts.jsonl", "w") as fh:
        for x in pl("slack_call_confirmation"):
            fh.write(json.dumps(x) + "\n")
    cc = {}
    for x in pl("closer_contact"):
        cc.setdefault(x["lead_id"], []).append({k: v for k, v in x.items() if k != "lead_id"})
    json.dump(cc, open(f"{work}/closer_contact.json", "w"))
    json.dump({x["lead_id"]: {k: v for k, v in x.items() if k != "lead_id"} for x in pl("text_confirmation")},
              open(f"{work}/text_confirms.json", "w"))
    # Judgments the runs made by hand (step 7 transcripts) and the leads they pinned to a booking are kept as they are.
    # (Step 7c note overrides aren't saved to Supabase, so a welcome miss a note excused can show up here as a miss.)
    json.dump({x["lead_id"]: x["judgment"] for x in pl("judgment_override")}, open(f"{work}/overrides.json", "w"))
    json.dump({x["event_uri"]: x["lead_id"] for x in pl("lead_fix")}, open(f"{work}/lead_fix.json", "w"))
    # Scope: every direct discovery booking created in the window, with its Close meeting candidates (as scope.py).
    users = {u["email"].lower(): u for u in json.load(open(f"{dump}/users.json"))["data"] if u.get("email")}
    lo_t, hi_t = p(lo + "T05:00:00Z"), p(hi + "T05:00:00Z") + timedelta(days=1)
    events = {}
    for e in pl("calendly_event"):
        if e["event_type"].endswith("3de6762f19f4") and lo_t <= p(e["created"]) < hi_t:
            events[e["uri"]] = e      # the newest copy saved wins (status, cancellation)
    scope = []
    for e in events.values():
        host = (e["hosts"] or [""])[0].lower()
        uid = users.get(host, {}).get("id")
        s = p(e["start"])
        cands = [m for m in meets if m.get("user_id") == uid and p(m["starts_at"]) == s]
        scope.append(dict(e, host=host, uid=uid, close=[(m["id"], m["lead_id"], m["status"], m["title"]) for m in cands]))
    json.dump(scope, open(f"{work}/scope.json", "w"))
    print(len(scope), "bookings to rebuild")


KEEP = ("queue", "alert_lead", "lead_id", "w", "w_required", "w_reason", "w_due", "w_speed_min", "w_daybefore_text")


def diff(dump, work):
    old = {r["row"]["event"]: r["row"] for r in rows(dump, "calls")}
    new = {r["event"]: r for r in json.load(open(f"{work}/calls_new.json"))}
    fixes = {}
    for ev, n in sorted(new.items(), key=lambda kv: kv[1]["call_date"]):
        o = old.get(ev)
        if not o or o.get("queue") != "Not in his queue":
            continue
        if n.get("queue") == "Not in his queue":
            # Dec 4: still not in his queue; add why (closer's / should reach Gino / gap) for the management card.
            if n.get("nq_kind") and not o.get("nq_kind"):
                fixes[ev] = {"was": {"queue": "Not in his queue", "nq_kind": None},
                             "set": {"nq_kind": n["nq_kind"], "nq_reason": n["nq_reason"]}}
            continue
        fx = {"was": {"queue": o.get("queue"), "w_required": o.get("w_required")},
              "set": {k: n[k] for k in KEEP if k in n and k != "lead_id"}}
        # The lead changes where the booking's own alert named another lead (duplicates: Daniel Day, Tim Canaley).
        if n.get("lead_id") and n["lead_id"] != o.get("lead_id"):
            fx["set"]["lead_id"] = n["lead_id"]
        # A welcome call already judged on the tracker stays as it is; only one marked "Not in his queue" is replaced.
        if o.get("w_required") != "Not in his queue":
            for k in ("w", "w_required", "w_reason", "w_due", "w_speed_min", "w_daybefore_text"):
                fx["set"].pop(k, None)
        # A welcome call that becomes a new miss in a ramp week (before the KPIs started) isn't scored after the fact:
        # those weeks are closed. From the week of Nov 23 it goes to Reviews like any miss, for Sheila and Jay to decide.
        elif fx["set"].get("w_required") == "Yes" and not (n.get("w") or {}).get("finished") \
                and str(n.get("w_due") or "")[:10] < KPI_FROM:
            fx["set"] = {k: v for k, v in fx["set"].items() if not k.startswith("w")}
            fx["set"].update(w=None, w_required="No", w_reason="Reached his queue (tracker fix, Dec 4); ramp week, not scored after the fact")
        if isinstance(fx["set"].get("w"), dict):
            fx["set"]["w"] = {k: v for k, v in fx["set"]["w"].items() if k != "notes"}   # call notes: lead details stay out of git
        fixes[ev] = fx
        w = n.get("w") or {}
        print(f'{o["call_date"]} {o["lead_name"][:24]:24} {o.get("queue")} -> {n["queue"]}; welcome {o.get("w_required")} -> '
              f'{fx["set"].get("w_required", o.get("w_required"))}'
              + (f' (dials {w.get("dials")}, finished {w.get("finished")}, {w.get("dropoff")})' if "w" in fx["set"] and w else ""))
    json.dump(fixes, open(f"{HERE}/row_fixes.json", "w"), indent=1, default=str)
    print(len(fixes), "rows corrected ->", f"{HERE}/row_fixes.json")


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare(*sys.argv[2:6])
    elif sys.argv[1] == "diff":
        diff(sys.argv[2], sys.argv[3])
