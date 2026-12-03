"""Offline: print the Supabase reads for the weekly management card (Call Confirmation Specialist, weekly results).

Usage: python3 -I weekly/plan.py SEND DIR      (SEND = the Monday it goes out, US Eastern, YYYY-MM-DD)

The card is the third image in the Monday "Weekly setter review" thread in #setter-leadership (Sheila, Dec 3, 2026;
the routine is prompts/weekly-setter-review-routine.md in sheila-smbdh/outbound-setter). It covers last week,
Sunday to Saturday (Sheila, Dec 3, 2026; calls by the day they were scheduled), as the nightly tracker run saved it in
Supabase: source confirm_week_sun (call confirmation) and recovery_week_sun (call recovery) in call_confirm_raw_records,
keyed by the Sunday. Gino's own tracker weeks (confirm_week, recovery_week) stay Monday to Sunday.

Prints one line per read, `<output file> <url>`. Run each as its own inline curl, from DIR, copying the URL exactly:
    curl -s "<url>" -o <output file>
Prints SKIP when SEND isn't a Monday. No network.
"""
import os, sys
from datetime import date, timedelta

BASE = "https://suoblmuvrmyfmuvlhqce.supabase.co/rest/v1"
send, d = date.fromisoformat(sys.argv[1]), sys.argv[2]
if send.weekday() != 0:
    print("SKIP: the weekly card goes out on Mondays only")
    sys.exit(0)
os.makedirs(d, exist_ok=True)
wk0 = send - timedelta(days=8)   # the Sunday before last
for f, u in (
    ("cc_runs.json", f"{BASE}/call_confirm_runs?select=run_id,today,data_through,status&status=eq.ok&order=run_id.desc&limit=1"),
    ("cc_week.json", f"{BASE}/call_confirm_raw_records?select=payload&source=eq.confirm_week_sun&record_id=eq.{wk0}"),
    ("rec_week.json", f"{BASE}/call_confirm_raw_records?select=payload&source=eq.recovery_week_sun&record_id=eq.{wk0}"),
):
    print(f, u)
