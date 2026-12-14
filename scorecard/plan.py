"""Offline: work out which day(s) this morning's scorecard covers and print the Supabase reads to run.

Usage: python3 -I scorecard/plan.py TODAY DIR      (TODAY = today's date in US Eastern, YYYY-MM-DD)

Prints one line per read: `<output file> <url>`. Run each as its own inline curl (see scorecard/ROUTINE.md):
    curl -s "<url>" -o <DIR>/<output file>
Also writes DIR/plan.json for build_card.py. No network.

Which days:
- Tuesday to Friday: the day before (the scored day).
- Monday: Friday is the scored day; Saturday and Sunday go in the "Weekend (not scored)" line, and last week's calls
  (Monday to Sunday) go in the "Last week's call confirmation" box (cc_week.json, saved nightly by the tracker run; Dec 3).
- Saturday and Sunday: nothing is sent (prints SKIP).
- A scored day Gino took off (#sales-time-off): build_card.py prints SKIP (Dec 3).
"""
import json, os, sys
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
BASE = "https://suoblmuvrmyfmuvlhqce.supabase.co/rest/v1"
GINO = "user_7U4Qw9J25dXEBpvkRXkEJUswf2RLo646IuuPxybyuNo"

today, d = date.fromisoformat(sys.argv[1]), sys.argv[2]
os.makedirs(d, exist_ok=True)
wd = today.weekday()  # Mon = 0
if wd >= 5:
    print("SKIP: no scorecard on weekends")
    sys.exit(0)
day = today - timedelta(days=3 if wd == 0 else 1)
weekend = [day + timedelta(days=1), day + timedelta(days=2)] if wd == 0 else []
last = weekend[-1] if weekend else day
utc = lambda x: datetime.combine(x, time(0), ET).astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")

plan = {"today": today.isoformat(), "day": day.isoformat(), "weekend": [w.isoformat() for w in weekend]}
json.dump(plan, open(f"{d}/plan.json", "w"))

reads = [
    ("runs.json", f"{BASE}/call_confirm_runs?select=run_id,today,data_through,status&status=eq.ok&order=run_id.desc&limit=1"),
    ("daily.json", f"{BASE}/call_confirm_daily?select=day,row&day=gte.{day}&day=lte.{last}"),
    ("reviews.json", f"{BASE}/call_confirm_reviews?select=day,checkpoint,kind,lead_name,what_happened,note,decision"
                     f"&day=eq.{day}&order=checkpoint,lead_name"),
    ("dials.json", f"{BASE}/call_confirm_raw_records?select=occurred_at&source=eq.close_call"
                   f"&payload->>user_id=eq.{GINO}&payload->>direction=eq.outbound"
                   f"&occurred_at=gte.{utc(day)}&occurred_at=lt.{utc(last + timedelta(days=1))}&order=occurred_at"),
]
# Nov 24: call recovery. The scored day's numbers, and the week's two funnels (this week's lost calls; older lost
# calls + backlog). On Monday the scored day is Friday, so the week is last week.
wk0 = day - timedelta(days=day.weekday())
lastwk0 = wk0   # the week of the scored day: on Monday that is last week (Friday is scored)
reads += [
    ("rec_days.json", f"{BASE}/call_confirm_raw_records?select=payload&source=eq.recovery_day&record_id=gte.{lastwk0}&record_id=lte.{last}"),
    ("rec_weeks.json", f"{BASE}/call_confirm_raw_records?select=payload&source=eq.recovery_week&record_id=eq.{lastwk0}"),
]
# Dec 14 (Sheila): the recovered calls that showed on the scored day (and, on Mondays, over the weekend), one line each
# in the card's text with the lead's Close link, so Sheila and Jay can check each show. Only calls whose new date has
# come and gone and that showed: show_date is set only then (recovery.py).
reads.append(("rec_shows.json", f"{BASE}/call_confirm_raw_records?select=payload&source=eq.recovery_row"
                                f"&payload->>show_date=gte.{day}&payload->>show_date=lte.{last}"))
# Dec 3: a day Gino took off (his post in #sales-time-off, saved by the morning tracker run) gets no scorecard.
reads.append(("days_off.json", f"{BASE}/call_confirm_raw_records?select=record_id,payload&source=eq.gino_time_off&record_id=eq.{day}"))
# Dec 3 (Sheila): Monday card only, last week's call confirmation box. The nightly tracker run saves one summary per
# week (source confirm_week), even on weeks no Monday card goes out.
if weekend:
    reads.append(("cc_week.json", f"{BASE}/call_confirm_raw_records?select=payload&source=eq.confirm_week&record_id=eq.{lastwk0}"))
plan["rec_week"] = lastwk0.isoformat()
json.dump(plan, open(f"{d}/plan.json", "w"))
for f, u in reads:
    print(f, u)
