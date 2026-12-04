"""Offline: the day-before alerts for calls a closer moved 2+ days out (Sheila, Dec 4). No network.

Usage: python3 -I moved_alerts.py DIR TODAY       (TODAY as in the runbook: yesterday's date; the run's real date is TODAY+1)
Reads DIR/calls_new.json (build.py) and DIR/slack_alerts*.jsonl / slack_alerts_prev_*.json (alerts already posted).
Writes DIR/moved_alerts.json: [{"event", "lead_id", "text"}], one per call to post in #call-confirmation this morning.

A call gets one alert, on the morning of its day before, or of the Friday before when that day is a weekend (Sunday and
Monday calls have no day-before call in the SOP, so theirs only asks him to confirm, with no 5:45 cancel), when it didn't reach his queue because the closer
moved it 2+ days out and the new invite still isn't accepted (build.py nq_kind "gino"), it's still on the calendar, and
no "RESCHEDULED CALL" alert was already posted for that lead in the last 3 days.
"""
import glob, json, sys
from datetime import date, datetime, timedelta

D, TODAY = sys.argv[1], date.fromisoformat(sys.argv[2])
REAL = TODAY + timedelta(days=1)                 # the run starts at 5:41am ET the next day

posted = []
for f in glob.glob(f"{D}/slack_alerts*.jsonl"):
    posted += [json.loads(l) for l in open(f) if l.strip()]
for f in glob.glob(f"{D}/slack_alerts_prev_*.json"):
    d = json.load(open(f))
    posted += [x["payload"] for x in d if isinstance(x, dict) and "payload" in x] if isinstance(d, list) else []
since = (REAL - timedelta(days=3)).isoformat()
done = {a.get("lead_id") for a in posted if a.get("type") == "RESCHEDULED CALL" and str(a.get("posted_at_et", "")) >= since}

name = lambda s: " ".join(w.capitalize() if w.isupper() else w for w in s.split())
out = []
def alert_day(cd):
    d = cd - timedelta(days=1)
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


if REAL.weekday() < 5:
    for r in sorted(json.load(open(f"{D}/calls_new.json")), key=lambda r: (r["call_date"], r.get("call_et") or "")):
        if (r.get("nq_kind") == "gino" and r.get("queue") == "Not in his queue" and r.get("calendly_status") == "Active"
                and r.get("invite_now") != "Accepted" and alert_day(date.fromisoformat(r["call_date"])) == REAL
                and r.get("lead_id") and r["lead_id"] not in done):
            cd = date.fromisoformat(r["call_date"])
            t = datetime.strptime(r["call_et"], "%I:%M %p").strftime("%I:%M %p")
            db = cd - timedelta(days=1)
            ask = ("Please do the day-before call today, and the 5:45pm MT cancel if it's still not accepted." if db == REAL
                   else f"Please call them today to confirm (a {cd.strftime('%A')} call: no 5:45 cancel).")
            text = ("*RESCHEDULED CALL - PLEASE CONFIRM TODAY*\n"
                    f"Lead Name: {name(r['lead_name'])}\n"
                    f"Lead Email: {r.get('email') or ''}\n"
                    f"Date & Time: {cd.strftime('%A, %B %d, %Y')} — {t} ET\n"
                    f"Closer: {r.get('closer') or ''}\n"
                    f"Close Profile: https://app.close.com/lead/{r['lead_id']}/\n"
                    f"*The closer moved this call and it isn't in your smart view. {ask}*")
            out.append({"event": r["event"], "lead_id": r["lead_id"], "text": text})
            done.add(r["lead_id"])
json.dump(out, open(f"{D}/moved_alerts.json", "w"), indent=1)
print(len(out), "day-before alerts for calls the closer moved ->", f"{D}/moved_alerts.json")
