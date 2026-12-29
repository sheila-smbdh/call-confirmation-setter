"""Offline: write the v2 tracker workbook (.xlsx) from calls2.json. No network.
Usage: python3 -I export2.py DIR OUT.xlsx
"""
import json, sys
from datetime import datetime, date
from zoneinfo import ZoneInfo
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment

D, OUTF, TODAY_S = sys.argv[1], sys.argv[2], sys.argv[3]
from datetime import timedelta as _td
TODAY = date.fromisoformat(TODAY_S)
from datetime import time as _tm
if datetime.now(ZoneInfo("America/New_York")) < datetime.combine(TODAY, _tm(20, 0), ZoneInfo("America/New_York")):   # mid-shift run: today isn't over yet
    TODAY = TODAY - _td(days=1)
ALL_DAYS = [date(2026, 11, 10) + _td(days=i) for i in range((TODAY - date(2026, 11, 10)).days + 1)]
ET = ZoneInfo("America/New_York")
RUN_AT = datetime.now(ET).strftime("%b %-d, %Y, %-I:%M %p ET")
rows = json.load(open(f"{D}/calls_all.json"))
try:   # Dec 3: days Gino took off (his posts in #sales-time-off, RUNBOOK step 4)
    DAYS_OFF = json.load(open(f"{D}/days_off.json"))
except FileNotFoundError:
    DAYS_OFF = {}
FONT = "Arial"
HDR = PatternFill("solid", fgColor="1F3864")
FILL = {"Call": "D9E1F2", "Welcome": "E2EFDA", "Day-before": "FFF2CC", "5:45": "FCE4D6", "Check": "EDEDED", "Follow-up": "DDEBF7"}
TITLE = {"Call": "Call", "Welcome": "Welcome call", "Day-before": "Day-before call", "5:45": "5:45 resolution", "Check": "Logging and outcome",
         "Follow-up": "Daily follow-up calls (booked 2+ days out)"}

def dt(s):
    return datetime.fromisoformat(s).astimezone(ET) if s else None

def yn(v):
    return "" if v is None else (v if isinstance(v, str) else ("Yes" if v else "No"))

def headers(ws, groups, fills, titles, hdr_row=2):
    start = 1
    for j in range(1, len(groups) + 2):
        if j == len(groups) + 1 or groups[j - 1][0] != groups[start - 1][0]:
            g = groups[start - 1][0]
            if j - 1 > start:
                ws.merge_cells(start_row=1, start_column=start, end_row=1, end_column=j - 1)
            c = ws.cell(1, start, titles.get(g, g))
            c.font = Font(name=FONT, bold=True)
            c.alignment = Alignment(horizontal="center")
            for k in range(start, j):
                ws.cell(1, k).fill = PatternFill("solid", fgColor=fills.get(g, "FFFFFF"))
            start = j
    for j, g in enumerate(groups, 1):
        c = ws.cell(hdr_row, j, g[1])
        c.font = Font(name=FONT, bold=True, color="FFFFFF")
        c.fill = HDR
        c.alignment = Alignment(wrap_text=True, vertical="top")

wb = Workbook()
# ======================= Calls =======================
ws = wb.active
ws.title = "Calls"
cols = [("Call", n) for n in ("Lead", "Close lead", "Closer", "Call date", "Call time (ET)", "Call time (lead's time zone)", "Lead time zone",
                             "Booked date (ET)", "Booked time (ET)", "Booking type", "In his queue", "Calendly status",
                             "Cancelled or rescheduled at (ET)", "Cancelled by", "Invite accepted at (ET)", "Invite declined at (ET)", "Invite status now")]
cols += [("Welcome", n) for n in ("Required", "Why", "Due date", "Due time (ET)", "Touched", "First dial (ET)", "Speed to lead (min)", "On time",
                                  "Dials", "Double dial", "Connected", "Voicemail", "Text sent", "Finished", "Drop-off")]
cols += [("Day-before", n) for n in ("Due date (by 5:45pm MT)", "Required", "Why", "Counts toward gate", "Touched", "Dials", "Double dial",
                                     "Connected", "Voicemail", "Text sent", "Finished", "Drop-off")]
cols += [("5:45", n) for n in ("Due date (5:45pm MT)", "Required", "Why", "Counts toward gate", "Result")]
cols += [("Check", n) for n in ("Gino's last Call Confirmation value", "Gino's last call outcome", "Gino's last status change",
                                "Logging check", "Call happened?", "Source")]
# Nov 19: follow-up columns go last, so the Management tab's fixed references to earlier Calls columns don't move.
cols += [("Follow-up", n) for n in ("Days due", "Days finished", "Days missed", "Detail")]
C = {k: get_column_letter(j) for j, k in enumerate(cols, 1)}
headers(ws, cols, FILL, TITLE)
rows.sort(key=lambda r: (r["booked_date"], dt(r.get("w_due")) or datetime.max.replace(tzinfo=ET), r["lead_name"]))
dcell = lambda s: date.fromisoformat(s) if s else None
fus = lambda r: r.get("fu") or []

def fu_detail(r):
    out = []
    for f in fus(r):
        d_ = date.fromisoformat(f["date"]).strftime("%a %b %-d")
        if f.get("counts") != "Yes":
            out.append(f"{d_}: not due ({f['reason']})")
        elif f["cp"]["finished"]:
            out.append(f"{d_}: done" + (" (connected)" if f["cp"]["connected"] else "") + (f" (excused: {f['cp']['excused']})" if f["cp"].get("excused") else ""))
        else:
            out.append(f"{d_}: {f['cp']['dropoff']}")
    return "; ".join(out)
for i, r in enumerate(rows, 3):
    w, b = r.get("w"), r.get("db")
    wd = dt(r.get("w_due")) if r.get("w_required") not in ("No",) and r.get("w_due") else None
    v = {
        ("Call", "Lead"): r["lead_name"],
        ("Call", "Close lead"): f'=HYPERLINK("https://app.close.com/lead/{r["lead_id"]}/","Open in Close")' if r["lead_id"] else "",
        ("Call", "Closer"): r["closer"], ("Call", "Call date"): dcell(r["call_date"]), ("Call", "Call time (ET)"): r["call_et"],
        ("Call", "Call time (lead's time zone)"): r["call_local"], ("Call", "Lead time zone"): r["lead_tz"],
        ("Call", "Booked date (ET)"): dcell(r["booked_date"]), ("Call", "Booked time (ET)"): r["booked_et"],
        ("Call", "Booking type"): r["booking_type"], ("Call", "In his queue"): r["queue"],
        ("Call", "Calendly status"): r["calendly_status"], ("Call", "Cancelled or rescheduled at (ET)"): r["cancelled_at_et"],
        ("Call", "Cancelled by"): r["cancelled_by"], ("Call", "Invite accepted at (ET)"): r["accepted_at"],
        ("Call", "Invite declined at (ET)"): r["declined_at"], ("Call", "Invite status now"): r["invite_now"],
        ("Welcome", "Required"): r["w_required"], ("Welcome", "Why"): r["w_reason"],
        ("Welcome", "Due date"): wd.date() if wd else None, ("Welcome", "Due time (ET)"): wd.strftime("%-I:%M %p") if wd else "",
        ("Welcome", "Touched"): yn(w["touched"]) if w else "",
        ("Welcome", "First dial (ET)"): dt(w["first_dial"]).strftime("%b %-d %-I:%M %p") if w and w.get("first_dial") else "",
        ("Welcome", "Speed to lead (min)"): r.get("w_speed_min") if w else None, ("Welcome", "On time"): yn(w["on_time"]) if w else "",
        ("Welcome", "Dials"): w["dials"] if w else None, ("Welcome", "Double dial"): w["double_dial"] if w else "",
        ("Welcome", "Connected"): yn(w["connected"]) if w else "", ("Welcome", "Voicemail"): yn(w["voicemail"]) if w else "",
        ("Welcome", "Text sent"): yn(w["text"]) if w else "", ("Welcome", "Finished"): yn(w["finished"]) if w else "",
        ("Welcome", "Drop-off"): w["dropoff"] if w else "",
        ("Day-before", "Due date (by 5:45pm MT)"): dcell(r["db_date"]) if r["db_required"] != "No" else None,
        ("Day-before", "Required"): r["db_required"], ("Day-before", "Why"): r.get("db_reason", ""),
        ("Day-before", "Counts toward gate"): r["db_counts"],
        ("Day-before", "Touched"): yn(b["touched"]) if b else "", ("Day-before", "Dials"): b["dials"] if b else None,
        ("Day-before", "Double dial"): b["double_dial"] if b else "", ("Day-before", "Connected"): yn(b["connected"]) if b else "",
        ("Day-before", "Voicemail"): yn(b["voicemail"]) if b else "", ("Day-before", "Text sent"): yn(b["text"]) if b else "",
        ("Day-before", "Finished"): yn(b["finished"]) if b else "", ("Day-before", "Drop-off"): b["dropoff"] if b else "",
        ("5:45", "Due date (5:45pm MT)"): dcell(r["db_date"]) if r.get("r_required") != "No" else None,
        ("5:45", "Required"): r.get("r_required", ""), ("5:45", "Why"): r.get("r_reason", ""),
        ("5:45", "Counts toward gate"): r["r_counts"], ("5:45", "Result"): r.get("r_result", ""),
        ("Check", "Gino's last Call Confirmation value"): r["last_field"], ("Check", "Gino's last call outcome"): r["last_outcome"],
        ("Check", "Gino's last status change"): r["gino_status"], ("Check", "Logging check"): r["check"],
        ("Check", "Call happened?"): r["happened"], ("Check", "Source"): r["happened_src"],
        ("Follow-up", "Days due"): sum(1 for f in fus(r) if f.get("counts") == "Yes") or None,
        ("Follow-up", "Days finished"): sum(1 for f in fus(r) if f.get("counts") == "Yes" and f["cp"]["finished"]) or None,
        ("Follow-up", "Days missed"): sum(1 for f in fus(r) if f.get("counts") == "Yes" and not f["cp"]["finished"]) or None,
        ("Follow-up", "Detail"): fu_detail(r),
    }
    for j, k in enumerate(cols, 1):
        c = ws.cell(i, j, v.get(k))
        c.font = Font(name=FONT, color="0563C1" if k == ("Call", "Close lead") else "000000")
        if isinstance(v.get(k), date):
            c.number_format = "mmm d, yyyy"
# Hidden last column: the full row data, so the next nightly run can merge without re-pulling history.
JC = len(cols) + 1
ws.cell(2, JC, "Row data (used by the daily update; don't edit)").font = Font(name=FONT, bold=True)
for i, r in enumerate(rows, 3):
    ws.cell(i, JC, json.dumps(r, default=str))
ws.column_dimensions[get_column_letter(JC)].hidden = True
LAST = len(rows) + 2
ws.freeze_panes = "B3"
wide = {"Lead": 22, "Detail": 60, "Why": 34, "Drop-off": 22, "Logging check": 70, "Gino's last Call Confirmation value": 40, "In his queue": 18,
        "Gino's last status change": 26, "Cancelled or rescheduled at (ET)": 20, "Invite accepted at (ET)": 17, "Invite declined at (ET)": 17}
for j, (g, n) in enumerate(cols, 1):
    ws.column_dimensions[get_column_letter(j)].width = wide.get(n, 13)
ws.row_dimensions[2].height = 45
ws.cell(1, 1).comment = Comment(
    "Source: #call-confirmation Slack alerts, Close (lead status history, meetings, Gino's calls, texts and Call Confirmation field, "
    "calendar Accepted/Declined emails, call transcripts), Calendly (direct discovery event type), #closer-eod. Refreshed by the nightly update, last run "
    + RUN_AT + ". One row per booked call. Rules are on the Definitions tab.", "Claude")

# ======================= Recovery (Nov 24: one row per lost call) =======================
import os as _os
REC = json.load(open(f"{D}/rec_rows.json")) if _os.path.exists(f"{D}/rec_rows.json") else []
REC_DAILY = json.load(open(f"{D}/rec_daily.json")) if _os.path.exists(f"{D}/rec_daily.json") else {}
rc = wb.create_sheet("Recovery")
rcols = [("Lost", n) for n in ("Lead", "Close lead", "Advisor", "Original call (ET)", "Type", "Found by", "In recovery since (ET)")]
rcols += [("Seq", n) for n in ("First attempt (ET)", "Day 1", "Day 2", "Day 3", "Day 4", "Day 5", "Resched. request: first call (min)",
                               "Call Recovery field now", "Status")]
rcols += [("Rebook", n) for n in ("Rebooked at (ET)", "New call (ET)", "New call closer", "Calendar", "Booked by (Calendly)",
                                  "Activity logged?", "Others who contacted the lead", "Credit?")]
rcols += [("Bonus", n) for n in ("New call result", "Show date", "Bonus ($)", "Bonus week (Mon)")]
RCL = {k: get_column_letter(j) for j, k in enumerate(rcols, 1)}
headers(rc, rcols, {"Lost": "D9E1F2", "Seq": "DDEBF7", "Rebook": "FFF2CC", "Bonus": "E2EFDA"},
        {"Lost": "The lost call", "Seq": "His 5-day sequence (starts at his first attempt)", "Rebook": "Rebook", "Bonus": "Bonus"})
fdt = lambda s: datetime.fromisoformat(s).astimezone(ET).strftime("%a %b %-d %-I:%M %p") if s else ""
def daycell(x):
    if not x:
        return ""
    d_ = date.fromisoformat(x["date"]).strftime("%a %b %-d")
    st = x["status"]
    if st == "ahead":
        return f"{d_}: due"
    if st == "not due":
        return "N/A" if x.get("what") == "N/A" else f"{d_}: – {x.get('what', '')}"
    mark = {"done": "✓", "missed": "✗", "not scored": "(not scored)"}[st]
    extra = "" if x.get("field", "Yes") == "Yes" else f" · field: {x['field']}"
    return f"{d_}: {mark} {x.get('what', '')}{extra}"
REC.sort(key=lambda r: r["start"], reverse=True)
for i, r in enumerate(REC, 3):
    dd_ = {x["day"]: x for x in r.get("days") or []}
    v = {("Lost", "Lead"): r["lead_name"],
         ("Lost", "Close lead"): f'=HYPERLINK("https://app.close.com/lead/{r["lead_id"]}/","Open in Close")',
         ("Lost", "Advisor"): r.get("advisor", ""), ("Lost", "Original call (ET)"): fdt(r.get("orig_call")),
         ("Lost", "Type"): r["type"], ("Lost", "Found by"): r["found_by"], ("Lost", "In recovery since (ET)"): fdt(r["start"]),
         ("Seq", "First attempt (ET)"): fdt(r.get("first_attempt")) or "not yet",
         ("Seq", "Resched. request: first call (min)"): r.get("rr_minutes") if "rr_on_time" in r else None,
         ("Seq", "Call Recovery field now"): r.get("field_now", ""), ("Seq", "Status"): r["status"],
         ("Rebook", "Rebooked at (ET)"): fdt(r.get("rebooked_at")), ("Rebook", "New call (ET)"): fdt(r.get("new_call")),
         ("Rebook", "New call closer"): r.get("new_call_closer", ""), ("Rebook", "Calendar"): r.get("calendar", ""),
         ("Rebook", "Booked by (Calendly)"): r.get("booked_by", ""), ("Rebook", "Activity logged?"): r.get("activity_logged", ""),
         ("Rebook", "Others who contacted the lead"): r.get("others_between", ""), ("Rebook", "Credit?"): r.get("credit", ""),
         ("Bonus", "New call result"): r.get("result", ""), ("Bonus", "Show date"): dcell(r.get("show_date")),
         ("Bonus", "Bonus ($)"): r.get("bonus") or 0, ("Bonus", "Bonus week (Mon)"): dcell(r.get("bonus_week"))}
    for k in range(1, 6):
        v[("Seq", f"Day {k}")] = "Before tracking (his field)" if k < (r.get("start_day") or 1) else daycell(dd_.get(k))
    for j, k in enumerate(rcols, 1):
        c = rc.cell(i, j, v.get(k))
        c.font = Font(name=FONT, color="0563C1" if k == ("Lost", "Close lead") else "000000")
        if isinstance(v.get(k), date):
            c.number_format = "mmm d, yyyy"
        if k == ("Bonus", "Bonus ($)"):
            c.number_format = '"$"#,##0'
        t = str(v.get(k) or "")
        if k[1].startswith("Day ") and ": ✗" in t or k == ("Rebook", "Activity logged?") and t == "No" or k == ("Rebook", "Credit?") and t.startswith("No"):
            c.fill = PatternFill("solid", fgColor="FBE1DF")
        elif k[1].startswith("Day ") and ": ✓" in t or t == "Yes" or (k == ("Bonus", "Bonus ($)") and v.get(k)):
            c.fill = PatternFill("solid", fgColor="E2EFDA")
        elif t in ("Upcoming", "Not looked up yet"):
            c.fill = PatternFill("solid", fgColor="FFF2CC")
RJC = len(rcols) + 1
rc.cell(2, RJC, "Row data (used by the daily update; don't edit)").font = Font(name=FONT, bold=True)
for i, r in enumerate(REC, 3):
    rc.cell(i, RJC, json.dumps(r, default=str))
rc.column_dimensions[get_column_letter(RJC)].hidden = True
for j, (g_, n) in enumerate(rcols, 1):
    rc.column_dimensions[get_column_letter(j)].width = {"Lead": 22, "Status": 26, "Found by": 22, "Others who contacted the lead": 24,
                                                        "Credit?": 28, "Call Recovery field now": 30}.get(n, 30 if n.startswith("Day ") else 16)
rc.row_dimensions[2].height = 45
rc.freeze_panes = "B3"
rc.cell(1, 1).comment = Comment("One row per lost call (no-show, cancel, reschedule request, or a backlog lead he worked), newest first. "
    "Built by the daily update from Close (recovery status changes, his calls and texts, the Call Recovery field, Call Confirmation "
    "Specialist activities, meetings) and Calendly (who scheduled the rebook). Rules are on the Definitions tab. Last run " + RUN_AT + ".", "Claude")

# ======================= Daily (v3: same columns for every category) =======================
dy = wb.create_sheet("Daily")
col = lambda g, n: f"Calls!${C[(g, n)]}:${C[(g, n)]}"
rng = lambda g, n: f"Calls!${C[(g, n)]}$3:${C[(g, n)]}$2000"
WD, WR, WB = col("Welcome", "Due date"), col("Welcome", "Required"), col("Call", "Booking type")
BD, BR, BG = col("Day-before", "Due date (by 5:45pm MT)"), col("Day-before", "Required"), col("Day-before", "Counts toward gate")
RD, RR, RG = col("5:45", "Due date (5:45pm MT)"), col("5:45", "Required"), col("5:45", "Counts toward gate")
CD, HP = col("Call", "Call date"), col("Check", "Call happened?")
spec = [("", "Date", None, "ddd mmm d")]
pos = {}
def add(g, h, f, nf="0"):
    spec.append((g, h, f, nf))
    pos[(g, h)] = get_column_letter(len(spec))
def L(g, h):
    return pos[(g, h)]

def block(g, base, grp, step_rng_filter, extra_speed):
    """base: COUNTIFS criteria string (without closing paren) selecting the checkpoints that count for this category."""
    cnt = lambda more="": f"COUNTIFS({base}{more})"
    f = lambda n, v: f',{col(grp, n)},"{v}"'
    add(g, "Due", "=" + cnt())
    add(g, "Touched", "=" + cnt(f("Touched", "Yes")))
    add(g, "Touched %", f"=IF({L(g,'Due')}{{r}}=0,0,{L(g,'Touched')}{{r}}/{L(g,'Due')}{{r}})", "0%")
    add(g, "Got them on the phone (done)", "=" + cnt(f("Connected", "Yes")))
    add(g, "No answer", "=" + cnt(f("Touched", "Yes") + f("Connected", "No")))
    add(g, "No answer: all 3 steps done", "=" + cnt(f("Connected", "No") + f("Finished", "Yes")))
    add(g, "No answer: all 3 steps %", f"=IF({L(g,'No answer')}{{r}}=0,0,{L(g,'No answer: all 3 steps done')}{{r}}/{L(g,'No answer')}{{r}})", "0%")
    add(g, "Finished", f"={L(g,'Got them on the phone (done)')}{{r}}+{L(g,'No answer: all 3 steps done')}{{r}}")
    add(g, "Finished %", f"=IF({L(g,'Due')}{{r}}=0,0,{L(g,'Finished')}{{r}}/{L(g,'Due')}{{r}})", "0%")
    add(g, "Double dial %", f"=IF(({cnt(f('Double dial','Yes'))}+{cnt(f('Double dial','No'))})=0,0,{cnt(f('Double dial','Yes'))}/({cnt(f('Double dial','Yes'))}+{cnt(f('Double dial','No'))}))", "0%")
    if extra_speed:
        add(g, "On time %", f"=IF({L(g,'Touched')}{{r}}=0,0,{cnt(f('On time','Yes'))}/{L(g,'Touched')}{{r}})", "0%")
        add(g, "Avg speed to lead (min)", f'=IFERROR(AVERAGEIFS({col("Welcome","Speed to lead (min)")},{base}),"")', "0")
    add(g, "Steps missed or not called", '=IFERROR(TEXTJOIN("; ",TRUE,FILTER(' + rng("Call", "Lead") + '&" ("&' + rng(grp, "Drop-off") + '&")",'
        + step_rng_filter + ',' + rng(grp, "Finished") + '="No")),"none")', "@")

wbase = lambda bt: f'{WD},$A{{r}},{WR},"Yes",{WB},"{bt}"'
wfilt = lambda bt: f'{rng("Welcome","Due date")}=$A{{r}},{rng("Welcome","Required")}="Yes",{rng("Call","Booking type")}="{bt}"'
block("Welcome: during-shift bookings", wbase("During shift"), "Welcome", wfilt("During shift"), True)
block("Welcome: overnight bookings", wbase("Overnight"), "Welcome", wfilt("Overnight"), True)
add("Welcome: not counted", "Accepted at booking (no call needed)", f'=COUNTIFS({WD},$A{{r}},{WR},"Accepted at booking")')
add("Welcome: not counted", "Not in his queue", f'=COUNTIFS({WD},$A{{r}},{WR},"Not in his queue")')
block("Day-before calls", f'{BD},$A{{r}},{BR},"Yes",{BG},"Yes"', "Day-before",
      f'{rng("Day-before","Due date (by 5:45pm MT)")}=$A{{r}},{rng("Day-before","Required")}="Yes",{rng("Day-before","Counts toward gate")}="Yes"', False)
add("Day-before calls", "Can't tell if due", f'=COUNTIFS({BD},$A{{r}},{BR},"Can\'t tell")')
add("Day-before calls", "Not in his queue", f'=COUNTIFS({BD},$A{{r}},{BR},"Not in his queue")')
g = "5:45 resolutions"
add(g, "Needed a cancel", f'=COUNTIFS({RD},$A{{r}},{RR},"Yes",{RG},"Yes")')
add(g, "Cancelled", f'=COUNTIFS({RD},$A{{r}},{RR},"Yes",{RG},"Yes",{col("5:45","Result")},"Cancelled")')
add(g, "Not cancelled", f'=COUNTIFS({RD},$A{{r}},{RR},"Yes",{RG},"Yes",{col("5:45","Result")},"Not cancelled")')
add(g, "Cancellation %", f"=IF({L(g,'Needed a cancel')}{{r}}=0,0,{L(g,'Cancelled')}{{r}}/{L(g,'Needed a cancel')}{{r}})", "0%")
add(g, "Cancelled on the day of the call", f'=COUNTIFS({RD},$A{{r}},{RR},"Yes",{col("5:45","Result")},"Cancelled on the day*")')
add(g, "Not cancelled (names)", '=IFERROR(TEXTJOIN("; ",TRUE,FILTER(' + rng("Call", "Lead") + ',' + rng("5:45", "Due date (5:45pm MT)") + '=$A{r},'
    + rng("5:45", "Required") + '="Yes",' + rng("5:45", "Counts toward gate") + '="Yes",' + rng("5:45", "Result") + '="Not cancelled")),"none")', "@")
add(g, "Can't tell if needed", f'=COUNTIFS({RD},$A{{r}},{RR},"Can\'t tell")')
add(g, "Not in his queue", f'=COUNTIFS({RD},$A{{r}},{RR},"Not in his queue")')
DS, OV, DB = "Welcome: during-shift bookings", "Welcome: overnight bookings", "Day-before calls"
# Nov 19: daily follow-up calls count toward the gate (KPI 1). Their block is added at the end of the Daily tab (below),
# so these columns keep their letters for the Management tab; FUC/FUF are filled in once those columns exist.
add("100% gate", "Checkpoints that count", f"={L(DS,'Due')}{{r}}+{L(OV,'Due')}{{r}}+{L(DB,'Due')}{{r}}+{L(g,'Needed a cancel')}{{r}}+{{FUC}}{{r}}")
add("100% gate", "Finished", f"={L(DS,'Finished')}{{r}}+{L(OV,'Finished')}{{r}}+{L(DB,'Finished')}{{r}}+{L(g,'Cancelled')}{{r}}+{{FUF}}{{r}}")
add("100% gate", "Gate %", f"=IF({L('100% gate','Checkpoints that count')}{{r}}=0,0,{L('100% gate','Finished')}{{r}}/{L('100% gate','Checkpoints that count')}{{r}})", "0%")
lc = col("Check", "Logging check"); bd = col("Call", "Booked date (ET)")
add("Logging check", "Logged as accepted", f'=COUNTIFS({bd},$A{{r}},{lc},"?*")')
add("Logging check", "Verified in calendar", f'=COUNTIFS({bd},$A{{r}},{lc},"Verified*")')
add("Logging check", "Valid (phone, text or tech issue)", f'=COUNTIFS({bd},$A{{r}},{lc},"Valid*")')
add("Logging check", "Logging errors", f'=COUNTIFS({bd},$A{{r}},{lc},"Logging error*")')
cg = "Calls on this date in the tracker"
add(cg, "Scheduled", f"=COUNTIFS({CD},$A{{r}})")
add(cg, "Showed", f'=COUNTIFS({CD},$A{{r}},{HP},"Showed*")')
add(cg, "No-show", f'=COUNTIFS({CD},$A{{r}},{HP},"No-show*")')
add(cg, "Cancelled or rescheduled", f'=COUNTIFS({CD},$A{{r}},{HP},"Cancelled")+COUNTIFS({CD},$A{{r}},{HP},"Rescheduled")')
add(cg, "Unknown or needs confirmation", f'=COUNTIFS({CD},$A{{r}},{HP},"Unknown")+COUNTIFS({CD},$A{{r}},{HP},"Needs confirmation")+COUNTIFS({CD},$A{{r}},{HP},"Zoom never started")')
# Daily follow-up calls: one call can have several follow-up days, so these are values counted here, not formulas.
FU = "Daily follow-up calls"
fu_by_day = {}
for r in rows:
    for f in fus(r):
        if f.get("counts") == "Yes":
            fu_by_day.setdefault(f["date"], []).append((r, f["cp"]))
def fu_val(h):
    def v(d):
        xs = fu_by_day.get(d, [])
        due = len(xs); tch = sum(1 for _, c in xs if c["touched"]); con = sum(1 for _, c in xs if c["connected"])
        na = sum(1 for _, c in xs if c["touched"] and not c["connected"]); nad = sum(1 for _, c in xs if not c["connected"] and c["finished"])
        fin = sum(1 for _, c in xs if c["finished"])
        dd = [c["double_dial"] for _, c in xs if c["double_dial"] in ("Yes", "No")]
        return {"Due": due, "Touched": tch, "Touched %": tch / due if due else 0, "Got them on the phone (done)": con, "No answer": na,
                "No answer: all steps done (double dial + voicemail)": nad, "No answer: all steps %": nad / na if na else 0, "Finished": fin,
                "Finished %": fin / due if due else 0, "Double dial %": dd.count("Yes") / len(dd) if dd else 0,
                "Steps missed or not called": "; ".join(f"{r_['lead_name']} ({c['dropoff']})" for r_, c in xs if not c["finished"]) or "none"}[h]
    return v
for h, nf in (("Due", "0"), ("Touched", "0"), ("Touched %", "0%"), ("Got them on the phone (done)", "0"), ("No answer", "0"),
              ("No answer: all steps done (double dial + voicemail)", "0"), ("No answer: all steps %", "0%"), ("Finished", "0"),
              ("Finished %", "0%"), ("Double dial %", "0%"), ("Steps missed or not called", "@")):
    add(FU, h, fu_val(h), nf)
spec[:] = [(gg, h, (ff.replace("{FUC}", L(FU, "Due")).replace("{FUF}", L(FU, "Finished")) if isinstance(ff, str) else ff), nf)
           for gg, h, ff, nf in spec]
# Nov 24: call recovery (information only; never part of the 100% gate or the bonus check). Recovered calls that showed
# and the bonus are formulas on the Recovery tab, so Management -> Daily -> Recovery rows can be checked by clicking.
RG_ = "Call recovery (information only)"
def rv(k, k2=None):
    return lambda d: (REC_DAILY.get(d, {}).get(k, 0) if k2 is None else
                      (f"{REC_DAILY[d][k2]}/{REC_DAILY[d][k]}" if REC_DAILY.get(d, {}).get(k) else ""))
for h, f_, nf in (("New lost calls: no-shows", rv("new_ns"), "0"), ("New lost calls: cancels", rv("new_cxl"), "0"),
                  ("New lost calls: reschedule requests", rv("new_rr"), "0"), ("Backlog leads started", rv("new_backlog"), "0"),
                  ("Reschedule requests called in 15 min (during shift)", rv("rr_due", "rr_ok"), "@"),
                  ("Day 1 full sequence", rv("d1_due", "d1_ok"), "@"), ("Days 2-5 on schedule", rv("d25_due", "d25_ok"), "@"),
                  ("Recovery logging errors", rv("log_err"), "0"), ("Lost calls worked", rv("worked"), "0"), ("Reached", rv("reached"), "0"),
                  ("Rebooked by Gino", rv("rebooked"), "0")):
    add(RG_, h, f_, nf)
add(RG_, "Recovered calls that showed",
    f'=COUNTIFS(INDIRECT("Recovery!{RCL[("Bonus", "Show date")]}:{RCL[("Bonus", "Show date")]}"),$A{{r}},INDIRECT("Recovery!{RCL[("Bonus", "Bonus ($)")]}:{RCL[("Bonus", "Bonus ($)")]}"),">0")')
add(RG_, "Recovery bonus ($)",
    f'=SUMIFS(INDIRECT("Recovery!{RCL[("Bonus", "Bonus ($)")]}:{RCL[("Bonus", "Bonus ($)")]}"),INDIRECT("Recovery!{RCL[("Bonus", "Show date")]}:{RCL[("Bonus", "Show date")]}"),$A{{r}})', '"$"#,##0')
# Sheila, Dec 8: the inputs the Management tab's weekly KPIs add up, by day. A day Gino took off (#sales-time-off) shows
# "Day off" in every call confirmation column (SUMIFS skips text), so its checkpoints are left out of KPI 1, KPI 2 and the
# Weekly tab's gate, not just excused. Misses are matched to their Reviews row by key, so only checkpoints that are still
# a miss today count: a Reviews row for a checkpoint that later stopped counting (the call was cancelled, the closer was
# already in contact) is ignored, instead of being capped at "Missed" as before.
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from reviews import items as _review_items   # the same misses and keys the Reviews tab uses
MISS_KEYS = {}
for _it in _review_items(rows):
    if _it[3] == "Miss":
        MISS_KEYS.setdefault(_it[1].isoformat(), []).append(_it[7])
KG = "Weekly KPIs (working days only)"
def rv_count(decision):
    def v(d):
        ks = MISS_KEYS.get(d, [])
        if not ks:
            return 0
        arr = ";".join('"' + k.replace('"', '""') + '"' for k in ks)
        return f'=SUMPRODUCT(COUNTIFS(Reviews!$L:$L,{{{arr}}},Reviews!$D:$D,"Miss",Reviews!$H:$H,"{decision}"))'
    return v
add(KG, "Working day", lambda d: "Day off" if d in DAYS_OFF else ("Weekend" if date.fromisoformat(d).weekday() >= 5 else "Yes"), "@")
add(KG, "During-shift welcome calls first dialed within 15 min",
    f'=COUNTIFS({WD},$A{{r}},{WR},"Yes",{WB},"During shift",{col("Welcome", "On time")},"Yes")')
add(KG, "Misses now", f"={L('100% gate','Checkpoints that count')}{{r}}-{L('100% gate','Finished')}{{r}}")
add(KG, "Misses excused", rv_count("Excused"))
add(KG, "Misses that count", rv_count("Counts as a miss"))
add(KG, "Misses still to decide", f"=MAX(0,{L(KG,'Misses now')}{{r}}-{L(KG,'Misses excused')}{{r}}-{L(KG,'Misses that count')}{{r}})")
OFF_GROUPS = {DS, OV, DB, "5:45 resolutions", "100% gate", FU, KG}
spec.append(("", "Notes", None, "@"))
names = [(gg, h) for gg, h, ff, n in spec]
DF = {DS: "E2EFDA", OV: "C6E0B4", "Welcome: not counted": "EDEDED", DB: "FFF2CC", "5:45 resolutions": "FCE4D6", "100% gate": "D9E1F2",
      "Logging check": "EDEDED", cg: "EDEDED", "Daily follow-up calls": "DDEBF7", "": "FFFFFF", RG_: "E2EFDA", KG: "FFF2CC"}
headers(dy, names, DF, {})
notes = {"2026-11-10": "First day. Jay told Gino to do welcome calls only, so Nov 10 day-before calls and 5:45 cancels (for Nov 11 calls) don't count toward the gate.",
         "2026-11-11": "Day-before and 5:45 columns are for the next day's calls (Friday covers Saturday to Monday calls)."}
for d_, o in DAYS_OFF.items():
    notes.setdefault(d_, "Day off (Gino's post in #sales-time-off): not a working day, so nothing was due. Its checkpoints are left out of "
                         "every KPI and the weekly gate (Sheila, Dec 8).")
for d_ in ALL_DAYS:
    notes.setdefault(d_.isoformat(), "Weekend: no shift. Anything Gino did is still captured." if d_.weekday() >= 5 else "")
for i, d in enumerate([d_.isoformat() for d_ in ALL_DAYS], 3):
    for j, (gg, h, ff, nf) in enumerate(spec, 1):
        v = date.fromisoformat(d) if h == "Date" else (notes[d] if h == "Notes" else (ff(d) if callable(ff) else ff.format(r=i)))
        if d in DAYS_OFF and gg in OFF_GROUPS and h != "Working day":
            v = "Day off"   # Sheila, Dec 8: not a working day, so nothing is due (left out of every KPI)
        c = dy.cell(i, j, v)
        c.font = Font(name=FONT, color="0000FF" if h == "Date" else "000000")
        c.number_format = nf
        if h in ("Steps missed or not called", "Not cancelled (names)"):
            c.alignment = Alignment(wrap_text=True, vertical="top")
for j, (gg, h, ff, nf) in enumerate(spec, 1):
    dy.column_dimensions[get_column_letter(j)].width = 45 if h in ("Steps missed or not called", "Not cancelled (names)") else 12
for i in range(3, len(ALL_DAYS) + 3):
    dy.cell(i, len(spec) - 1).alignment = Alignment(wrap_text=True, vertical="top")
dy.column_dimensions["A"].width = 13
dy.column_dimensions[get_column_letter(len(spec))].width = 70
dy.row_dimensions[2].height = 60
dy.freeze_panes = "B3"

# ======================= Weekly =======================
wk = wb.create_sheet("Weekly")
inwk = lambda c: f'SUMIFS(Daily!${c}:${c},Daily!$A:$A,">="&$A{{r}},Daily!$A:$A,"<="&$B{{r}})'
wcols = [("Week starting (Mon)", date(2026, 11, 9), "mmm d, yyyy"), ("Week ending (Sun)", "=A{r}+6", "mmm d, yyyy")]
for lab, gg in (("During-shift welcome", DS), ("Overnight welcome", OV), ("Day-before", DB)):
    wcols += [(f"{lab}: due", "=" + inwk(L(gg, "Due")), "0"), (f"{lab}: touched", "=" + inwk(L(gg, "Touched")), "0"),
              (f"{lab}: finished", "=" + inwk(L(gg, "Finished")), "0"), (f"{lab}: finished %", None, "0%")]
wcols += [("5:45 cancels needed", "=" + inwk(L("5:45 resolutions", "Needed a cancel")), "0"),
          ("5:45 cancels done", "=" + inwk(L("5:45 resolutions", "Cancelled")), "0"),
          ("Checkpoints that count", "=" + inwk(L("100% gate", "Checkpoints that count")), "0"),
          ("Finished", "=" + inwk(L("100% gate", "Finished")), "0"),
          # Sheila, Dec 8: the gate the same way as KPI 1 on the Management tab: days off left out (Daily shows "Day off"),
          # excused misses count as done, and misses still waiting on Reviews count against it until decided.
          ("Misses excused", "=" + inwk(L(KG, "Misses excused")), "0"),
          ("Gate % (after excused misses)", None, "0%"), ("Gate", None, "@"),
          ("Accepted at booking (no call needed)", "=" + inwk(L("Welcome: not counted", "Accepted at booking (no call needed)")), "0"),
          ("Logging errors", "=" + inwk(L("Logging check", "Logging errors")), "0"),
          ("Follow-up: due", "=" + inwk(L(FU, "Due")), "0"), ("Follow-up: touched", "=" + inwk(L(FU, "Touched")), "0"),
          ("Follow-up: finished", "=" + inwk(L(FU, "Finished")), "0"), ("Follow-up: finished %", None, "0%"),
          ("Recovery: lost calls worked", "=" + inwk(L(RG_, "Lost calls worked")), "0"),
          ("Recovery: rebooked by Gino", "=" + inwk(L(RG_, "Rebooked by Gino")), "0"),
          ("Recovery: recovered calls that showed", "=" + inwk(L(RG_, "Recovered calls that showed")), "0"),
          ("Recovery: bonus ($)", "=" + inwk(L(RG_, "Recovery bonus ($)")), '"$"#,##0'),
          ("Notes", "Partial week: Gino started Tue Nov 10. Only Nov 10 and 11 are filled in so far. Gate week runs Monday to Sunday.", "@")]
wl = {h: get_column_letter(j) for j, (h, v, nf) in enumerate(wcols, 1)}
for j, (h, v, nf) in enumerate(wcols, 1):
    if v is None and h.endswith("finished %"):
        p = h[: -len(": finished %")]
        v = f"=IF({wl[p + ': due']}{{r}}=0,0,{wl[p + ': finished']}{{r}}/{wl[p + ': due']}{{r}})"
    elif h == "Gate % (after excused misses)":
        v = f"=IF({wl['Checkpoints that count']}{{r}}=0,0,({wl['Finished']}{{r}}+{wl['Misses excused']}{{r}})/{wl['Checkpoints that count']}{{r}})"
    elif h == "Gate":
        v = f'=IF({wl["Checkpoints that count"]}{{r}}=0,"",IF({wl["Gate % (after excused misses)"]}{{r}}>=1,"Pass","Fail"))'
    c = wk.cell(1, j, h)
    c.font = Font(name=FONT, bold=True, color="FFFFFF")
    c.fill = HDR
    c.alignment = Alignment(wrap_text=True, vertical="top")
    wk.column_dimensions[get_column_letter(j)].width = 13
    mondays = [date(2026, 11, 9) + _td(days=7 * k) for k in range((TODAY - date(2026, 11, 9)).days // 7 + 1)]
    for rr, mon in enumerate(mondays, 2):
        vv = mon if j == 1 else v
        c = wk.cell(rr, j, vv.format(r=rr) if isinstance(vv, str) and vv.startswith("=") else
                    ("Week of Nov 9: Gino started Tue Nov 10." if (h == "Notes" and rr == 2) else ("" if h == "Notes" else vv)))
        c.number_format = nf
        c.font = Font(name=FONT, color="0000FF" if j == 1 else "000000")
wk.column_dimensions[get_column_letter(len(wcols))].width = 60
wk.row_dimensions[1].height = 60
wk.freeze_panes = "A2"

# ======================= Definitions =======================
df = wb.create_sheet("Definitions")
defs = [
    ("Which calls count", "Calendly bookings of the direct discovery event type (booked from the Typeform), including Kevin's bookings that show his own title. S2C calls and closer follow-ups are left out. A reschedule creates a new booking and a new row."),
    ("In his queue", "Where Gino could see the booking: a 'NEW CALL BOOKED' alert in #call-confirmation (Slack), and/or the lead moving to 'Needs Confirmation' or 'Needs Confirmation - Reschedule' (his confirmation smart views). A call rescheduled while the lead was still in Needs Confirmation stays in his smart view, so it counts too (Sheila, Dec 3), and a call he had with the lead in the 30 minutes before the reschedule counts as its welcome call. A call Gino moved himself while on the phone with the prospect (30 minutes before the reschedule) counts too (Dec 4). When the booking landed on a duplicate lead (the alert's lead, or one merged away since), the alert and status on that duplicate count (Dec 4). Calls the closer moved at or after the original call time, or after he confirmed, don't go back to his views. A call the closer moved 2+ days out whose new invite isn't accepted gets a 'RESCHEDULED CALL' alert in #call-confirmation on its day before (the Friday before for a Sunday or Monday call), posted by the morning run; it's in his queue from then on, for the day-before call and the 5:45 cancel (Dec 4). 'Not in his queue' means none of this happened. Those rows are shown but never count toward his gate."),
    ("Shift", "Monday to Friday, 9:00am to 6:00pm MT (11:00am to 8:00pm ET). All times in this file are ET unless the column says otherwise."),
    ("Booking type", "During shift: booked between 11:00am and 8:00pm ET on a weekday. Overnight: booked any other time; it belongs to the start of his next shift."),
    ("Welcome call: due", "During shift: 15 minutes after booking. Overnight: 30 minutes after his next shift starts (11:30am ET)."),
    ("Accepted at booking", "The prospect accepted the calendar invite before the welcome call was due (and before Gino dialed). No welcome call is needed, so it's left out of the due count."),
    ("Invite accepted / declined at", "From the calendar response emails ('Accepted:' / 'Declined:') that the closer's calendar sends and Close stores on the lead."),
    ("Speed to lead", "Minutes from booking (or from the start of his shift, for overnight bookings) to his first dial on that lead. A dial before that (an overnight booking he called after hours) counts as 0."),
    ("Touched", "At least one outbound dial by Gino on that lead inside the checkpoint's window. Every window runs to midnight MT of its day, not just his shift: work after 6pm MT counts (Sheila, Nov 18 for welcome calls, Nov 20 for all checkpoints)."),
    ("Double dial", "A second dial within 3 minutes of the first. 'N/A' when the first dial was answered."),
    ("Connected", "A call with a 'Conversation' outcome, a call screener he got through, an answered call of 45 seconds or more with no voicemail, or the prospect calling him back."),
    ("Voicemail / Text sent", "Counted only when he didn't connect. From Nov 17, welcome calls (new and overnight bookings) need double dial + voicemail only (except a 2+ days out booking first called on the day before, from Nov 19), and daily follow-up calls never need a text; day-before calls still need the text (sales leadership call, Nov 18; Sheila applied it from Nov 17 in #cc-gino). Texts must be sent or delivered; drafts don't count. One voicemail anywhere in the checkpoint is enough: the last call right before the 5:45 cancel doesn't need a second one (Sheila, Nov 16)."),
    ("Steps he can't do", "Not a miss: no voicemail option or a full mailbox ('No VM option'), a text that won't send, or a call the prospect picked up and hung up, or that dropped, before a voicemail could be left ('Hung up before voicemail': answered, no voicemail, under 30 seconds or logged 'No answer / hung up'), or a dial that never rang ('Didn't ring': Close logs it busy, blocked or failed with 0 seconds, a straight disconnect; Sheila, Nov 18). Before any item becomes a miss, his call and lead notes are read and checked against the Close activity: a note the activity backs up excuses the step; otherwise the note is shown on the Reviews row (Sheila, Nov 18). The double dial and the text are still required (Sheila, Nov 16). An answered call of 30-44 seconds with no outcome logged counts as the voicemail ('Voicemail likely (no outcome logged)': he spoke the voicemail onto an answering machine; Sheila, Nov 27); he should still log 'No Answer – Left Voicemail'."),
    ("Finished", "Connected, or double dial plus voicemail plus text (welcome calls from Nov 17 and daily follow-up calls: double dial plus voicemail). Drop-off names the missing steps."),
    ("Cancelled before he reached them", "If the prospect cancelled the call or declined the invite before his first dial, and he logged Call Confirmation 8, no welcome call is needed (Sheila, Nov 18)."),
    ("Day-before call", "Required when the invite isn't accepted at the start of his shift the day before the call and the lead is in his 'Meeting Tomorrow' view (status 'Needs Confirmation'). If Gino removed it from his view by wrongly logging it accepted, it still counts. If he logged it correctly and the prospect declined later, it doesn't. Not required when the welcome call falls on the day-before shift (e.g. booked overnight for the next day): that one call covers both (Nov 16). The window runs to midnight MT, so his calls right before the 5:45 cancel, a prospect calling him back, and anything he does after his shift count (Sheila, Nov 20)."),
    ("Daily follow-up call", "From Nov 19 (Sheila): a call booked 2+ days out (booked before the day before) whose invite still isn't accepted at the start of his shift gets one follow-up call each weekday after the welcome call and before the day before. Done = connected, or double dial + voicemail. No text: the only text for these bookings is the day-before text. Not due once the prospect accepted, confirmed by text, or the closer or a setter confirmed, or if the call was cancelled. No follow-ups on weekends (Monday calls: follow-ups run through Friday, with no day-before call or 5:45 cancel). Counts toward the 100% gate (KPI 1). One booking can have several follow-up days; each is its own Reviews item."),
    ("Booked the evening before the day before", "E.g. booked Tuesday 10pm for a Thursday call. It's booked 2+ days out, so his first call (on Wednesday, the day before) is also the day-before call: it needs the day-before text if he doesn't connect, and the 5:45 cancel still applies, even though the smart view shows it as an overnight booking (Sheila, Nov 19)."),
    ("Confirmed by phone", "If he spoke to the prospect on the day before (to midnight MT) and logged the outcome 'Conversation: Confirmed not Accepted' (or 'Confirmed and Accepted'), no 5:45 cancel is required, even if the invite still shows unaccepted (Sheila, #cc-gino Nov 16)."),
    ("Closer / Setter Confirmed", "If the closer or a setter already confirmed the call, he doesn't call (SOP, Nov 13). Once he logs Closer Confirmed or Setter Confirmed, no welcome, day-before call or 5:45 cancel is required."),
    ("In contact with the closer", "From Dec 3 (Sheila): if the prospect is already talking with the call's closer, Gino doesn't need to reach out. The run reads Close: a text or email from the prospect to the closer, or a connected call (45s+) between them, after the booking. Contact by the end of that day clears the welcome or follow-up call. The day-before call (contact by the end of that day) and the 5:45 cancel (contact before 5:45 MT) need recent contact: from two days before the day before. and marking it Confirmed is valid logging. The reason names the contact. Contact Close can't see (the closer's own phone) still needs him to log Closer Confirmed."),
    ("Confirmed by text", "If the prospect texts that they'll be on the call (e.g. \"See you Friday!\"), that counts as confirmed from then on: no day-before call or 5:45 cancel is required after it (Sheila, Nov 13). A question, a thanks on its own or a reschedule request doesn't count."),
    ("5:45 resolution", "Required when the invite still isn't accepted at 5:45pm MT the day before. Done = the call is cancelled in Calendly that day, whoever Calendly names as the canceller (cancelling through the prospect's link records the prospect's name; Nov 16). Next-day bookings (booked the day before the call) are never cancelled, so they don't need it (Sheila, #cc-gino, confirmed Nov 13 and Nov 18). Only calls booked 2+ days out get the 5:45 cancel. If Gino cancels a next-day booking anyway, the Result says so (not counted as a miss)."),
    ("Can't tell", "The invite is accepted now but there is no calendar response email to show when. These don't count toward the gate."),
    ("Counts toward gate", "Nov 10 day-before calls and 5:45 cancels don't count: Jay told Gino to do welcome calls only on his first day."),
    ("Weekends", "No shift on Saturday or Sunday, so nothing is due. Weekend bookings are overnight bookings, due at the start of Monday's shift. On Friday he does the day-before call and 5:45 cancel for Saturday calls only. Sunday and Monday calls have no day-before call or 5:45 cancel (SOP, Nov 13). The update still runs every day so anything Gino does on a weekend is captured."),
    ("Days off", "From Dec 3 (Sheila): a weekday Gino took off, per his post in #sales-time-off (the 'Sales Time Off' form: first and last day off), isn't a working day. From Dec 8 (Sheila): nothing is due that day, so every checkpoint dated that day (welcome calls, follow-ups, day-before calls, 5:45 cancels) is left out of KPI 1, KPI 2 and the Weekly tab's gate entirely, and the Daily tab shows 'Day off'. Its misses still go on the Reviews tab already marked Excused (J says 'Day off (Slack)') as a record, and no scorecard or pre-check is sent for that day. In call recovery it isn't a business day: the 5-day sequence pauses over it, and a reschedule request that lands that day has no 15-minute target. Logging errors still go to review, by the day the call was booked. A half day isn't a day off. If Sheila or Jay decide one of those items in #cc-gino, their decision wins."),
    ("100% gate", "Every checkpoint that counts must be finished: overnight and during-shift welcome calls, daily follow-up calls (from Nov 19), day-before calls and 5:45 cancels. Weekly, Monday to Sunday. Excused misses count as finished; misses still waiting on the Reviews tab count against it until decided. From Dec 8 (Sheila), only misses that still count today are matched to their Reviews row (by its key), and days he took off are left out."),
    ("Logging check", "Every time Gino recorded an invite as accepted (Call Confirmation 1, 3 or 9, the 'Confirmed and Accepted' outcome, or moving the lead to 'Confirmed'), it's checked against the calendar response emails at that moment. Not accepted then: the prospect's texts, his notes on the lead and his call transcript are read (Sheila, Nov 18). The prospect texted that they'll attend ('accept', 'I will be there') = valid (confirmed by text). The call transcript shows the prospect verbally confirmed they'll be on the call = valid (confirmed by phone), with or without a technical problem accepting (Sheila, Nov 24). Otherwise = logging error. If Sheila or Jay already approved it in #cc-gino, the Reviews row is filled in as Excused with a link."),
    ("Call recovery: lost call", "From Nov 24 (Sheila): a lead that lands in 'No Show - Recovery', 'Cancelled - Recovery' or 'Reschedule Request - Recovery', including his own 5:45 day-before cancels. A backlog lead he logs a Call Recovery day on gets a row too. Lost calls the closer never moved (found only by Zoom) aren't in his smart views, so they aren't scored. One row per lost call on the Recovery tab."),
    ("Weekly lost calls (management cards)", "From Dec 29 (Sheila): the weekly and monthly cards and the Monday scorecard's week line count lost calls from call-reviewer, with Close as the second check: first-time 45-minute discovery calls with a closer (direct, S2C, O2C or the closer's own link; no setter calls or follow-ups), by the day of the call. They also count calls that never got a recovery status, with the reason, so their totals differ from the Recovery and Daily tabs, which list the leads that landed in recovery."),
    ("Call recovery: 5-day sequence", "Starts at his first attempt, then 5 business days in a row. Day 1, 3 and 5: double dial, then voicemail and text if no one picks up. Days 2 and 4: double dial unless they pick up. Business days skip weekends and days Gino took off (Sheila, Dec 8). Reached = a conversation, a screener he got through, an answered call of 45+ seconds with no voicemail, or the lead calling back. Steps he can't do (no voicemail option, hung up before the voicemail, a dial that never rang, a text that won't send) aren't misses. An answered call of 30-44 seconds with no outcome logged counts as a voicemail ('VM likely'; Sheila, Nov 27), but he should log 'No Answer – Left Voicemail'. A backlog lead he started before tracking began picks up at the day his Call Recovery field says (Nov 27). A lead who asks to be contacted later: he creates a Close task for that date, which pauses the sequence. If the lead's recovery status is corrected (e.g. Reschedule Request to No Show) before his first call, the corrected type applies (Nov 27). Ends early on a rebook or 'Not Interested'. An open task of his on the lead pauses it until the task's date. Windows run to midnight MT."),
    ("Call recovery: reschedule request speed", "A reschedule request that lands during his shift is tracked for a first call within 15 minutes. Overnight ones, and ones that land on a day he took off, have no speed target (Sheila, Nov 24 and Dec 8)."),
    ("Call recovery: logging", "The Call Recovery field set to that day (Day 1-5, Not Interested or Rebooked) on each day he works it, and a Call Confirmation Specialist activity when he rebooks. A rebook with no activity, or an activity of his with no new booking that's still there a day later (one he deleted doesn't count; Nov 27), is a recovery logging error."),
    ("Call recovery: credit and bonus", "Credit needs all of: he touched the lead after it landed in recovery and before the rebook, the new call is on the closers' round robin (Calendly 'Discovery Call ... - O2C'), and Calendly names Gino as the person who scheduled it (he books it himself, logged in; never sends the link). $50 when the lead shows to that call (#closer-eod, then Zoom), once per original lost call; counted in the week the call shows. 'Others who contacted the lead' lists anyone else who called the lead in between, for Sheila and Jay to check."),
    ("Call recovery: no gate", "Recovery is his discretionary effort for the bonus (Sheila, Nov 24). Recovery misses go on Reviews marked Coaching only automatically (Sheila, Dec 9); Sheila or Jay can still decide one in #cc-gino. Nothing in recovery affects his base pay, his confirmation KPIs or whether the bonus pays, and the confirmation KPIs no longer gate the recovery bonus."),
    ("Call happened?", "In order: #closer-eod (Nero's EOD posts), then Zoom attendance on the Close meeting. If neither settles it: Unknown, ask Sheila. The EOD Tracker sheet, Sales Tracker and 2M tracker weren't checked in this version."),
]
for j, h in enumerate(["Term", "Meaning"], 1):
    c = df.cell(1, j, h)
    c.font = Font(name=FONT, bold=True, color="FFFFFF")
    c.fill = HDR
for i, (a, b) in enumerate(defs, 2):
    df.cell(i, 1, a).font = Font(name=FONT, bold=True)
    c = df.cell(i, 2, b)
    c.font = Font(name=FONT)
    c.alignment = Alignment(wrap_text=True, vertical="top")
df.column_dimensions["A"].width = 26
df.column_dimensions["B"].width = 110

# ======================= Data Sources =======================
ds = wb.create_sheet("Data Sources")
src = [
    (f"Calls!A2:{get_column_letter(len(cols))}{LAST}", "Slack", "#call-confirmation 'NEW CALL BOOKED' alerts", "Slack connector, run by Claude (nightly update)", "Alerts from the last 4 days, merged with earlier runs", RUN_AT),
    (f"Calls!A2:{get_column_letter(len(cols))}{LAST}", "Calendly", "Scheduled events and invitees, organization-wide", "Calendly connector, run by Claude (nightly update)", "Direct discovery event type, booked in the last 3 days or with a call from 3 days ago to 14 days ahead; older rows kept from earlier runs", RUN_AT),
    (f"Calls!A2:{get_column_letter(len(cols))}{LAST}", "Close", "Lead status changes, 45-minute meetings, Gino's calls, texts and Call Confirmation field history, calendar Accepted/Declined emails, call transcripts", "Close API, read-only, run by Claude (nightly update)", "Last 4 days of Gino's activity; last 30 days of status changes and calendar responses for those leads", RUN_AT),
    (f"Recovery!A2:{get_column_letter(len(rcols))}{len(REC) + 2}", "Close", "Lead status changes into the recovery statuses, Call Recovery field, all calls and Gino's texts on those leads, Call Confirmation Specialist activities, meetings, Gino's tasks", "Close API, read-only, run by Claude (nightly update)", "Everything since Nov 24 (backlog leads: since his first call)", RUN_AT),
    (f"Recovery!{RCL[('Rebook', 'Calendar')]}3:{RCL[('Rebook', 'Booked by (Calendly)')]}{len(REC) + 2}", "Calendly", "Rebooked events and invitees (event type, who scheduled it)", "Calendly connector, run by Claude (nightly update)", "Lookup by the lead's email from the day the call was lost", RUN_AT),
    (f"Calls!{C[('Check', 'Call happened?')]}3:{C[('Check', 'Source')]}{LAST}", "Slack", "#closer-eod (Nero EOD posts)", "Slack connector, run by Claude (nightly update)", "EOD posts for the last 4 days", RUN_AT),
]
for j, h in enumerate(["Written to", "Source", "Object", "Obtained via", "Query or request", "Run at"], 1):
    c = ds.cell(1, j, h)
    c.font = Font(name=FONT, bold=True, color="FFFFFF")
    c.fill = HDR
for i, row in enumerate(src, 2):
    for j, v in enumerate(row, 1):
        c = ds.cell(i, j, v)
        c.font = Font(name=FONT)
        c.alignment = Alignment(wrap_text=True, vertical="top")
for j, w in enumerate([20, 10, 42, 24, 60, 24], 1):
    ds.column_dimensions[get_column_letter(j)].width = w

wb.save(OUTF)
print("saved", OUTF, len(rows), "rows;", len(cols), "Calls columns;", len(spec), "Daily columns;", len(REC), "Recovery rows")
