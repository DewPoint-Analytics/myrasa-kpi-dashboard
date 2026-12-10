"""Generate 1,000 HYPOTHETICAL shopper visits for the MyRasa SmartMart demo dashboard.

Every value is invented. The patterns are set by hand so the visits tell the
same story as the dashboard's weekly and monthly demo tables, with realistic
differences between outlets, STP segments and checkout channels.
Outcomes use balanced sampling: within each pilot/comparison x outlet x segment
group, yes/no outcomes follow their designed rates by error diffusion and
continuous values walk an evenly spread sequence of normal draws. Each visit is
still a plain 0/1 or a number, but a filter on 25 visits shows the designed
pattern rather than coin-flip noise.
Run: python data/generate_visits.py   (writes data/visits.csv; seed fixed)
"""
import csv, math, random
from statistics import NormalDist
from datetime import date, timedelta

random.seed(20261210)
PILOT_START = date(2026, 2, 2)          # week 1 of the hypothetical pilot
N_PILOT, N_COMP = 600, 400

OUTLETS = [  # pilot outlet, matched comparison outlet, older-shopper tilt, outlet adoption effect, how strongly the pilot lands
    ("Petaling Jaya", "Subang Jaya", -0.04, 0.02, 1.2),
    ("Cheras", "Kepong", 0.00, 0.00, 0.9),
    ("George Town", "Bayan Lepas", 0.02, 0.00, 1.0),
    ("Johor Bahru", "Skudai", -0.02, 0.03, 1.3),
    ("Ipoh", "Taiping", 0.12, -0.04, 0.6),
]
# how strongly the pilot lands for each segment (multiplies the pilot's improvement over time)
SEG_GAIN = {"Gen Z & millennials": 1.4, "Working professionals": 1.2, "Young families": 1.0,
            "University students": 1.2, "Value-conscious households": 0.9, "Older shoppers": 0.2}
SEGMENTS = {  # weight, unassisted adj, easy adj (pilot), easy adj (comparison), repeat adj, basket RM, app planning, opt-in
    "Gen Z & millennials":       (0.22, 0.06, 0.05, 0.01, -0.01, 55, 0.60, 0.55),
    "Working professionals":     (0.18, 0.04, 0.03, 0.00, 0.00, 62, 0.55, 0.50),
    "Young families":            (0.18, 0.00, -0.01, -0.02, 0.05, 95, 0.40, 0.45),
    "University students":       (0.12, 0.05, 0.03, 0.01, -0.08, 35, 0.65, 0.60),
    "Value-conscious households":(0.18, -0.01, 0.00, 0.00, 0.03, 72, 0.45, 0.50),
    "Older shoppers":            (0.12, -0.15, -0.09, 0.02, -0.02, 65, 0.15, 0.25),
}
CHANNEL_MIX = {  # staffed lane, kiosk, scan & go (app), click & collect
    "Gen Z & millennials": (0.15, 0.40, 0.35, 0.10),
    "Working professionals": (0.15, 0.35, 0.30, 0.20),
    "Young families": (0.30, 0.35, 0.10, 0.25),
    "University students": (0.15, 0.45, 0.35, 0.05),
    "Value-conscious households": (0.35, 0.40, 0.10, 0.15),
    "Older shoppers": (0.60, 0.30, 0.05, 0.05),
}
CHANNELS = ["Staffed lane", "Self-checkout kiosk", "Scan & go (app)", "Click & collect"]
CH_MIN = {"Staffed lane": 0.0, "Self-checkout kiosk": -0.3, "Scan & go (app)": -1.5, "Click & collect": -2.5}
CH_COST = {"Staffed lane": 1.2, "Self-checkout kiosk": 0.3, "Scan & go (app)": 0.2, "Click & collect": 2.0}

clamp = lambda v, a=0.0, b=1.0: max(a, min(b, v))
ramp = lambda w, full=30: clamp(w / full) if w > 0 else 0.0
_acc, _seq = {}, {}
def bern(p, key):
    """Balanced yes/no: error diffusion within a group keeps its running rate on target."""
    a = _acc.get(key, random.uniform(-0.5, 0.5)) + clamp(p)
    out = 1 if a >= 0.5 else 0
    _acc[key] = a - out
    return out
def vdc(n):
    q, d = 0.0, 1.0
    while n: d *= 2; n, r = divmod(n, 2); q += r / d
    return q
def gauss(sd, key):
    """Evenly spread normal draws (van der Corput sequence, random start) within a group."""
    n, off = _seq.get(key, (1, random.random()))
    _seq[key] = (n + 1, off)
    u = (vdc(n) + off) % 1.0
    return NormalDist(0, sd).inv_cdf(min(max(u, 1e-6), 1 - 1e-6))

def pick(weights, keys):
    r, acc = random.random() * sum(weights), 0
    for w, k in zip(weights, keys):
        acc += w
        if r <= acc: return k
    return keys[-1]

def segment_for(older_tilt):
    keys = list(SEGMENTS); w = [SEGMENTS[k][0] for k in keys]
    w[keys.index("Older shoppers")] += older_tilt
    w[keys.index("Gen Z & millennials")] -= older_tilt / 2
    return pick(w, keys)

visits = []
for i in range(N_PILOT + N_COMP):
    pilot = i < N_PILOT
    o = OUTLETS[i % 5]
    week = random.randint(-11, 36)
    visits.append((week, random.randint(0, 6), pilot, o, segment_for(o[2])))
visits.sort(key=lambda v: (v[0], v[1]))

rows = []
for week, dow, pilot, o, seg in visits:
    outlet = o[0] if pilot else o[1]
    day = PILOT_START + timedelta(weeks=week - 1, days=dow)
    month = math.ceil(week / 4)
    s = SEGMENTS[seg]
    key = lambda f: (pilot, o[0], seg, f)
    r = ramp(week)
    gm = SEG_GAIN[seg] * o[4] if pilot else 1.0
    channel = pick(CHANNEL_MIX[seg], CHANNELS) if pilot else "Staffed lane"
    # pre-purchase
    app_planned = bern((s[6] + 0.15 * r) if pilot else s[6] * 0.5, key('app'))
    offer = bern(0.55 if seg == "Value-conscious households" else 0.35, key('offer')) if app_planned else 0
    opt_in = bern(s[7] + (0.05 * r if pilot else -0.1), key('optin'))
    # in-store
    med = (6.1 - 0.7 * r * gm if pilot else 6.15 - 0.1 * r) + CH_MIN[channel]
    med += {"Older shoppers": 0.6, "Working professionals": -0.5, "Young families": 0.4}.get(seg, 0)
    checkout = round(max(0.8, med) * math.exp(gauss(0.55, key('co'))), 1)
    self_service = channel in ("Self-checkout kiosk", "Scan & go (app)")
    unassisted = bern(0.84 + 0.07 * r * gm + s[1] + o[3], key('un')) if self_service else ""
    help_req = bern(0.40 if seg == "Older shoppers" else 0.16, key('help'))
    help_ok = bern(0.71 + 0.14 * r * gm - (0.05 if seg == "Older shoppers" else 0), key('hok')) if help_req else ""
    # post-purchase
    easy = bern((0.68 + 0.07 * r * gm + s[2]) if pilot else (0.666 + 0.035 * r + s[3]), key('easy'))
    rr = clamp(month / 6) if month > 0 else 0
    rep_p = (0.383 + 0.052 * rr * gm if pilot else 0.368 + 0.026 * rr) + s[4] + (0.02 if (seg == "Older shoppers" and not pilot) else 0)
    repeat = bern(rep_p, key('rep')) if month <= 6 else ""   # 90-day window not closed after month 6
    basket = round(s[5] * (1 + (0.08 * r * gm if pilot else 0.02 * r)) * math.exp(gauss(0.35, key('bk'))), 2)
    margin = round(basket * 0.22 - CH_COST[channel], 2)
    rows.append(dict(visit_id="", visit_date=day.isoformat(), week=week, month=month,
        group="Pilot outlets" if pilot else "Comparison outlets", outlet=outlet, matched_pilot=o[0],
        segment=seg, channel=channel, app_planned=app_planned, offer_redeemed=offer,
        personalisation_opt_in=opt_in, checkout_min=checkout, unassisted=unassisted,
        help_requested=help_req, help_within_standard=help_ok, rated_easy=easy,
        repeat_90d=repeat, basket_rm=basket, margin_rm=margin))

rows.sort(key=lambda r: (r["visit_date"], r["outlet"]))
for n, r in enumerate(rows, 1): r["visit_id"] = f"V{n:04d}"
with open(__file__.replace("generate_visits.py", "visits.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "visits written")
