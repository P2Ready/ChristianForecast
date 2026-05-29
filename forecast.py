from datetime import datetime, timedelta
import json
import numpy as np
import requests

# ============================================================
#  FORECAST DATA
#  This is where your analysis lives. Swap out the constants
#  below with whatever calculations you want — historical
#  averages, day-of-week patterns, streaks, vibes, etc.
# ============================================================

def chance_of_christian(day, precip, emma, weights):
    d = day - 1
    if emma[d] == 0:
        emma_factor = 0.0
    elif emma[d] == 1:
        emma_factor = 0.4
    coc = (weights[d] + emma_factor)*(1-(precip[d]/100.0))
    if coc > 1:
      coc = 1
    
    coc *= 100

    return coc

def desc(pct):
    if pct < 10:
        txt = "Boyless Day"
    elif pct < 20:
        txt = "Chance of Heavy WFH"
    elif pct < 30:
        txt = "WFH Front Incoming"
    elif pct < 45:
        txt = "Scattered Presence Expected"
    elif pct < 55:
        txt = "Mixed Signals Detected"
    elif pct < 70:
        txt = "Good Chance of He"
    elif pct < 85:
        txt = "High Christian Pressure System"
    else:
        txt = "Clear Skies, Full Presence"
    return txt

def icon(pct):
    if pct < 10:
        return "⛈️"
    elif pct < 20:
        return "🌩️"
    elif pct < 30:
        return "🌧️"
    elif pct < 45:
        return "🌦️"
    elif pct < 55:
        return "🌥️"
    elif pct < 70:
        return "⛅"
    elif pct < 85:
        return "🌤️"
    else:
        return "☀️"

def get_forecast() -> dict:

    # --- Your numbers go here ---
    # Each day: percentage (0-100), a short descriptor, and an emoji icon.
    # Order: Mon, Tue, Wed, Thu, Fri.

    # Chance of Rain
    precip = get_precip_chance()

    # Is he expecting to meet with Emma
    emma_meeting = [0,0,0,0,1]

    # Scale by day
    day_weights = [0.2, 0.3, 0.4, 0.5, 0.6]

    # Chances of Christian
    CoC = [chance_of_christian(1, precip, emma_meeting, day_weights),
           chance_of_christian(2, precip, emma_meeting, day_weights),
           chance_of_christian(3, precip, emma_meeting, day_weights),
           chance_of_christian(4, precip, emma_meeting, day_weights),
           chance_of_christian(5, precip, emma_meeting, day_weights)]

    raw = [
        {"pct": CoC[0], "descriptor": desc(CoC[0]),   "icon": icon(CoC[0])},
        {"pct": CoC[1], "descriptor": desc(CoC[1]),  "icon": icon(CoC[1])},
        {"pct": CoC[2], "descriptor": desc(CoC[2]),     "icon": icon(CoC[2])},
        {"pct": CoC[3], "descriptor": desc(CoC[3]),  "icon": icon(CoC[3])},
        {"pct": CoC[4], "descriptor": desc(CoC[4]),    "icon": icon(CoC[4])},
    ]

    # --------------------------------------------------------
    # Accent color is auto-assigned from the percentage —
    # no need to touch this.
    # --------------------------------------------------------
    def accent_for(pct):
        if pct >= 75: return "#2a6e2a"
        if pct >= 55: return "#5b8dee"
        if pct >= 40: return "#886622"
        if pct >= 25: return "#8855dd"
        return "#cc3333"

    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri"]

    days = []
    for i, d in enumerate(raw):
        days.append({
            "day":        day_names[i],
            "pct":        int(d["pct"]),
            "descriptor": d["descriptor"],
            "icon":       d["icon"],
            "accent":     accent_for(d["pct"]),
            "emma":       emma_meeting[i],
            "precip":     int(precip[i]),
        })

    # Work out the Monday of the current week for the label
    today      = datetime.today()
    monday     = today - timedelta(days=today.weekday())
    week_of    = monday.strftime("%b %-d, %Y")
    updated_at = today.strftime("%a %b %-d at %-I:%M %p")

    return {
        "weekOf":    week_of,
        "updatedAt": updated_at,
        "days":      days,
    }

### WEATHER PRECIPITATION ###

def get_precip_chance():
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": 51.0447,
        "longitude": -114.0719,
        "daily": "precipitation_probability_max",
        "timezone": "America/Denver",
        "forecast_days": 5,
    }
    resp = requests.get(url, params=params).json()
    return resp["daily"]["precipitation_probability_max"]  # list of 5 floats, Mon–Fri



# ============================================================
#  HTML GENERATION
#  Reads the template, injects the forecast JSON, writes
#  index.html next to this script. Run this file to refresh.
# ============================================================

def build_html(forecast: dict):
    data_json = json.dumps(forecast, ensure_ascii=False, indent=2)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Christian Weather Forecast</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet" />
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

    :root {{
      --bg-base:      #0f1117;
      --bg-card:      #161922;
      --border:       #1e2535;
      --border-mid:   #2a3450;
      --text-primary: #e8eaf0;
      --text-secondary: #5a6070;
      --text-muted:   #3d4455;
      --accent-blue:  #5b8dee;
    }}

    body {{
      background: var(--bg-base);
      color: var(--text-primary);
      font-family: 'Outfit', sans-serif;
      min-height: 100vh;
      padding: 3rem 1.5rem 4rem;
    }}

    .site-wrap {{ max-width: 880px; margin: 0 auto; }}

    .header {{ text-align: center; margin-bottom: 3rem; }}

    .location-line {{
      font-size: 11px;
      letter-spacing: 0.18em;
      text-transform: uppercase;
      color: var(--text-muted);
      font-family: 'Space Mono', monospace;
      margin-bottom: 0.6rem;
    }}

    .header h1 {{
      font-size: clamp(1.8rem, 4vw, 2.6rem);
      font-weight: 700;
      letter-spacing: -0.03em;
      margin-bottom: 0.4rem;
    }}

    .header h1 .name {{ color: var(--accent-blue); }}

    .header .subtitle {{
      font-size: 14px;
      color: var(--text-secondary);
      font-weight: 300;
      max-width: 480px;
      margin: 0 auto;
      line-height: 1.5;
    }}

    .section-label {{
      font-family: 'Space Mono', monospace;
      font-size: 10px;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.14em;
      margin-bottom: 1rem;
      display: flex;
      align-items: center;
      gap: 10px;
    }}

    .section-label::after {{
      content: '';
      flex: 1;
      height: 1px;
      background: var(--border);
    }}

    .forecast-grid {{
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 12px;
      margin-bottom: 1.25rem;
    }}

    @media (max-width: 600px) {{
      .forecast-grid {{ grid-template-columns: repeat(2, 1fr); }}
    }}

    .day-card {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 1.4rem 0.75rem 1.2rem;
      text-align: center;
      transition: border-color 0.2s ease, transform 0.2s ease;
      position: relative;
      overflow: hidden;
    }}

    .day-card::before {{
      content: '';
      position: absolute;
      bottom: 0; left: 0; right: 0;
      height: 3px;
      background: var(--accent);
      opacity: 0.55;
      border-radius: 0 0 18px 18px;
    }}

    .day-card:hover {{
      border-color: var(--border-mid);
      transform: translateY(-3px);
    }}

    .day-name {{
      font-size: 10px;
      font-weight: 700;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      color: var(--text-muted);
      font-family: 'Space Mono', monospace;
      margin-bottom: 1rem;
    }}

    .day-icon {{ font-size: 2.4rem; display: block; margin-bottom: 0.8rem; line-height: 1; }}

    .day-descriptor {{
      font-size: 11px;
      color: var(--text-secondary);
      margin-bottom: 0.9rem;
      min-height: 2.6em;
      line-height: 1.3;
      font-style: italic;
    }}

    .day-pct {{
      font-size: 1.65rem;
      font-weight: 700;
      font-family: 'Space Mono', monospace;
      letter-spacing: -0.04em;
    }}

    .pct-label {{
      font-size: 9px;
      color: var(--text-muted);
      letter-spacing: 0.1em;
      text-transform: uppercase;
      margin-top: 3px;
      font-family: 'Space Mono', monospace;
    }}

    .summary-bar {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 1.4rem 2rem;
      display: flex;
      align-items: center;
      gap: 1.5rem;
      margin-bottom: 1rem;
      flex-wrap: wrap;
    }}

    .summary-item {{ flex: 1; min-width: 100px; }}

    .summary-label {{
      font-size: 10px;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: var(--text-muted);
      font-family: 'Space Mono', monospace;
      margin-bottom: 4px;
    }}

    .summary-value {{ font-size: 1.05rem; font-weight: 600; }}
    .summary-value.mono {{ font-family: 'Space Mono', monospace; font-size: 1.35rem; }}

    .divider {{ width: 1px; height: 44px; background: var(--border); flex-shrink: 0; }}

    .verdict-pill {{
      background: #12151d;
      border: 1px solid var(--border-mid);
      border-radius: 999px;
      padding: 8px 18px;
      font-size: 12px;
      font-weight: 500;
      color: #7a8baa;
      letter-spacing: 0.03em;
      white-space: nowrap;
    }}

    .day-card .breakdown {{
      position: absolute;
      inset: 0;
      background: rgba(22, 25, 34, 0.95);
      border-radius: 18px;
      display: flex;
      flex-direction: column;
      justify-content: center;
      align-items: center;
      gap: 0.75rem;
      opacity: 0;
      transition: opacity 0.2s ease;
      padding: 1rem;
      pointer-events: none;
    }}

    .day-card:hover .breakdown {{
      opacity: 1;
    }}

    .breakdown-row {{
      font-size: 11px;
      color: var(--text-secondary);
      font-family: 'Space Mono', monospace;
      text-align: center;
      line-height: 1.5;
    }}

    .breakdown-row span {{
      color: var(--text-primary);
      font-weight: 700;
    }}

    .footer {{
      text-align: center;
      font-size: 10px;
      color: #252a38;
      font-family: 'Space Mono', monospace;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      margin-top: 1.5rem;
    }}
  </style>
</head>
<body>
<div class="site-wrap">

  <header class="header">
    <div class="location-line">📍 The Office &nbsp;·&nbsp; <span id="current-time">—</span></div>
    <h1>Will <span class="name">Christian</span> Show Up?</h1>
    <p class="subtitle">Your weekly office attendance forecast — powered by data, historical records, and a concerning amount of speculation.</p>
  </header>

  <div class="section-label" id="week-label">Weekly forecast</div>

  <div class="forecast-grid" id="forecast-grid"></div>

  <div class="summary-bar">
    <div class="summary-item">
      <div class="summary-label">Weekly avg</div>
      <div class="summary-value mono" id="avg-pct">—</div>
    </div>
    <div class="divider"></div>
    <div class="summary-item">
      <div class="summary-label">Best bet</div>
      <div class="summary-value" id="best-day">—</div>
    </div>
    <div class="divider"></div>
    <div class="summary-item">
      <div class="summary-label">Outlook</div>
      <div class="summary-value" id="outlook">—</div>
    </div>
    <div class="divider"></div>
    <div class="verdict-pill" id="verdict">Loading...</div>
  </div>

  <div class="footer" id="footer-stamp">Last updated: —</div>

</div>

<script>
  const FORECAST_DATA = {data_json};

  function pctColor(p) {{
    if (p >= 75) return "#4caf72";
    if (p >= 55) return "#7fbf55";
    if (p >= 40) return "#c9a83c";
    if (p >= 25) return "#d9703a";
    return "#e05050";
  }}

  function render(data) {{
    document.getElementById('week-label').textContent = `Week of ${{data.weekOf}}`;

    function tick() {{
      const t = new Date().toLocaleTimeString('en-CA', {{ hour: '2-digit', minute: '2-digit' }});
      document.getElementById('current-time').textContent = t;
    }}
    tick();
    setInterval(tick, 30000);

    const grid = document.getElementById('forecast-grid');
    grid.innerHTML = '';

    let totalPct = 0, bestDay = data.days[0];

    data.days.forEach(d => {{
      totalPct += d.pct;
      if (d.pct > bestDay.pct) bestDay = d;

      const card = document.createElement('div');
      card.className = 'day-card';
      card.style.setProperty('--accent', d.accent);
      card.innerHTML = `
        <div class="day-name">${{d.day}}</div>
        <span class="day-icon">${{d.icon}}</span>
        <div class="day-descriptor">${{d.descriptor}}</div>
        <div class="day-pct" style="color:${{pctColor(d.pct)}}">${{d.pct}}%</div>
        <div class="pct-label">chance</div>
        <div class="breakdown">
          <div class="breakdown-row">Emma Meeting: <span>${{d.emma === 1 ? 'Yes' : 'No'}}</span></div>
          <div class="breakdown-row">Chance of Rain: <span>${{d.precip}}%</span></div>
        </div>
      `;
      grid.appendChild(card);
    }});

    const avg = Math.round(totalPct / data.days.length);
    const avgEl = document.getElementById('avg-pct');
    avgEl.textContent = `${{avg}}%`;
    avgEl.style.color = pctColor(avg);

    document.getElementById('best-day').textContent = `${{bestDay.day}} (${{bestDay.pct}}%)`;

    let outlook, verdict;
    if (avg >= 65)      {{ outlook = "Favorable ☀️";  verdict = "High confidence: Christian likely in."; }}
    else if (avg >= 45) {{ outlook = "Uncertain 🌤️"; verdict = "Moderate week. Plan accordingly."; }}
    else if (avg >= 25) {{ outlook = "Grim 🌧️";      verdict = "Weak signal. Bring a friend instead."; }}
    else                {{ outlook = "Dire ⛈️";       verdict = "Christian has left the building. Permanently."; }}

    document.getElementById('outlook').textContent = outlook;
    document.getElementById('verdict').textContent = verdict;
    document.getElementById('footer-stamp').textContent = `Last updated: ${{data.updatedAt}}`;
  }}

  render(FORECAST_DATA);
</script>
</body>
</html>"""

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✅ index.html written — week of {forecast['weekOf']}")


if __name__ == "__main__":
    forecast = get_forecast()
    build_html(forecast)
