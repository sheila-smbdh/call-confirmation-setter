"""Offline: prospects already in contact with their closer (Sheila, Dec 3). No network.

Sheila, Dec 3: when the prospect is in contact with the closer (replying to the closer's texts or emails, or on a
call with the closer, e.g. telling the closer they got or accepted the invite), Gino doesn't need to reach out, and
those items aren't flagged. Before this he had to log Closer Confirmed to clear them, and Jay excused every one he
didn't (Nov 23, 24 and 25 cards).

What counts as contact, on the lead, from the booking on (build.py applies the time window and the closer):
  - a text from the prospect to the closer's Close number (inbound SMS whose user is the closer), with any text;
  - an email from the prospect to the closer (inbound email whose user is the closer, from a sender outside the
    company, not an automated calendar or Calendly notice);
  - a connected call between the closer and the prospect, either direction (answered, 45 seconds or more).
The day-before call and 5:45 cancel need recent contact (build.py: from two days before the day before).
The closer is the call's Calendly host (scope.json "uid"). Replies to anyone else (Helen's newsletter, another
closer) don't count. A closer who talks to the prospect outside Close (their own phone) isn't visible here: Gino
still logs Closer Confirmed for those, as before.

usage:
  python3 -I closer_contact.py DIR   -> DIR/closer_contact.json
Reads DIR/sms_lead_*.json, DIR/email_lead_*.json, DIR/call_lead_*.json (pulled per lead in runbook step 7b, for the
leads in text_check_leads.txt) and DIR/users.json. Keeps the contacts already in DIR/closer_contact.json (the precheck
seeds it from Supabase). Writes {"<lead_id>": [{"id", "at", "user_id", "who", "how", "what"}, ...]}, oldest first.
"""
import glob
import json
import os
import sys

DIR = sys.argv[1]
GINO = "user_7U4Qw9J25dXEBpvkRXkEJUswf2RLo646IuuPxybyuNo"
STAFF_DOM = ("smbdealhunter.xyz", "smbdealhunter.com", "dylanhelen.com")
AUTO = ("calendly.com", "calendar-notification@google.com", "noreply", "no-reply", "notifications@", "mailer-daemon",
        "postmaster", "zoom.us", "@google.com")

users = {u["id"]: u for u in json.load(open(os.path.join(DIR, "users.json")))["data"]}
uname = lambda uid: (f"{(users.get(uid) or {}).get('first_name', '')} {(users.get(uid) or {}).get('last_name', '')}".strip()
                     or uid or "")
path = os.path.join(DIR, "closer_contact.json")
out = json.load(open(path)) if os.path.exists(path) else {}
seen = {e["id"] for v in out.values() for e in v}


def data(pattern):
    for f in sorted(glob.glob(os.path.join(DIR, pattern))):
        d = json.load(open(f))
        for r in d.get("data", []) if isinstance(d, dict) else []:
            yield r


def add(r, how, what):
    uid = r.get("user_id")
    if not uid or uid == GINO or r.get("id") in seen or not r.get("lead_id"):
        return
    seen.add(r["id"])
    out.setdefault(r["lead_id"], []).append(dict(id=r["id"], at=r["date_created"], user_id=uid, who=uname(uid),
                                                 how=how, what=" ".join(what.split())[:120]))


for s in data("sms_lead_*.json"):
    if s.get("direction") in ("inbound", "incoming") and (s.get("text") or "").strip():
        add(s, "texted", s["text"])
for m in data("email_lead_*.json"):
    snd = (m.get("sender") or "").lower()
    if m.get("direction") in ("incoming", "inbound") and snd and not any(a in snd for a in AUTO) \
            and not any(d in snd for d in STAFF_DOM):
        add(m, "emailed", m.get("subject") or "")
for c in data("call_lead_*.json"):
    if c.get("disposition") == "answered" and (c.get("duration") or 0) >= 45:
        add(c, "talked by phone with", f"{c.get('duration')}s call")

for v in out.values():
    v.sort(key=lambda e: e["at"])
json.dump(out, open(path, "w"), indent=1)
print(sum(len(v) for v in out.values()), "contacts with someone other than Gino on", len(out), "leads")
