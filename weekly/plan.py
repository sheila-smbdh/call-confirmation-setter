"""Offline: print the Supabase reads for the weekly management card (Call Confirmation Specialist, weekly results).

Usage: python3 -I weekly/plan.py SEND DIR      (SEND = the Monday it goes out, US Eastern, YYYY-MM-DD)

The card is the third image in the Monday "Weekly setter review" thread in #setter-leadership (Sheila, Dec 3, 2026;
the routine is prompts/weekly-setter-review-routine.md in sheila-smbdh/outbound-setter). It covers last week,
Sunday to Saturday (calls by the day they were scheduled), the same dates as the setter funnel card (Sheila, Dec 3,
2026), as the nightly tracker run saved it in Supabase: source confirm_week_sun (call confirmation) and
recovery_week_sun (call recovery) in call_confirm_raw_records. Gino's own Monday card keeps Monday-to-Sunday weeks.

Monthly (Sheila, Dec 4, 2026): `python3 -I weekly/plan.py SEND DIR --month` (SEND = the day it goes out, the first
weekday of the month) prints the reads for the month before SEND, for the "Monthly setter review" thread
(prompts/monthly-setter-review-routine.md in sheila-smbdh/outbound-setter). No monthly summary is saved: the month is
rebuilt from the per-call rows already in Supabase (call_confirm_calls by the day the call was scheduled,
call_confirm_reviews, and the recovery_row records), with the same counting code the nightly run uses for the weeks
(tracker/pipeline/summaries.py). Paged reads: build.py stops if the last page is full.

Prints one line per read, `<output file> <url>`. Run each as its own inline curl, from DIR, copying the URL exactly:
    curl -s "<url>" -o <output file>
Prints SKIP when SEND isn't a Monday. No network.
"""
import os, sys
from datetime import date, timedelta

BASE = "https://suoblmuvrmyfmuvlhqce.supabase.co/rest/v1"
send, d = date.fromisoformat(sys.argv[1]), sys.argv[2]
RUNS = f"{BASE}/call_confirm_runs?select=run_id,today,data_through,status&status=eq.ok&order=run_id.desc&limit=1"
if "--month" in sys.argv[3:]:
    if send.weekday() >= 5:
        print("SKIP: the monthly card goes out on a weekday")
        sys.exit(0)
    last = send.replace(day=1) - timedelta(days=1)
    first = last.replace(day=1)
    os.makedirs(d, exist_ok=True)
    print("cc_runs.json", RUNS)
    for k in (0, 500, 1000, 1500):
        print(f"calls_{k}.json", f"{BASE}/call_confirm_calls?select=event_uri,call_date,row,last_run_id"
                                 f"&call_date=gte.{first}&call_date=lte.{last}&order=event_uri&limit=500&offset={k}")
    for k in (0, 1000, 2000):
        print(f"reviews_{k}.json", f"{BASE}/call_confirm_reviews?select=review_key,decision&kind=eq.Miss"
                                   f"&order=review_key&limit=1000&offset={k}")
    for k in (0, 1000, 2000):
        print(f"rec_rows_{k}.json", f"{BASE}/call_confirm_raw_records?select=record_id,payload,last_run_id"
                                    f"&source=eq.recovery_row&order=record_id&limit=1000&offset={k}")
    # Sheila, Dec 29: the month's lost calls (call-reviewer, lost.py) are saved inside the Sunday-to-Saturday weeks
    print("rec_lost_weeks.json", f"{BASE}/call_confirm_raw_records?select=record_id,payload,last_run_id&source=eq.recovery_week_sun"
                                 f"&record_id=gte.{first - timedelta(days=6)}&record_id=lte.{last}&order=record_id")
    sys.exit(0)
if send.weekday() != 0:
    print("SKIP: the weekly card goes out on Mondays only")
    sys.exit(0)
os.makedirs(d, exist_ok=True)
wk0 = send - timedelta(days=8)   # the Sunday before last
for f, u in (
    ("cc_runs.json", RUNS),
    ("cc_week.json", f"{BASE}/call_confirm_raw_records?select=payload&source=eq.confirm_week_sun&record_id=eq.{wk0}"),
    ("rec_week.json", f"{BASE}/call_confirm_raw_records?select=payload&source=eq.recovery_week_sun&record_id=eq.{wk0}"),
):
    print(f, u)
