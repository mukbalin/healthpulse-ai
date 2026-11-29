"""Landing page for HealthPulse AI.

Shown before the dashboard. It explains what the app is, what it is for and how
to use it in plain language, with a few interactive elements. It takes a
callback (to open the dashboard) and a dict of live stats, so it has no
dependency on the rest of the app.
"""
from __future__ import annotations

import streamlit as st

LANDING_CSS = """
<style>
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] { display: none !important; }
.block-container { max-width: 1180px; padding-top: 1.2rem; }
@keyframes hp-draw { 0% { stroke-dashoffset: 1400; } 70% { stroke-dashoffset: 0; } 100% { stroke-dashoffset: 0; opacity: 0; } }
@keyframes hp-float { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
@keyframes hp-fade { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
.l-hero { position: relative; overflow: hidden; border-radius: 26px; padding: 54px 52px 104px; color: #fff;
  background: radial-gradient(1200px 400px at 85% -10%, rgba(113,215,200,.35), transparent 60%),
              linear-gradient(120deg, #0B3B4A 0%, #0F6F7C 55%, #0F9D8A 100%);
  box-shadow: 0 24px 60px rgba(15,111,124,.28); animation: hp-fade .7s ease both; }
.l-hero .ecg { position: absolute; left: 0; right: 0; bottom: 14px; opacity: .55; pointer-events: none; }
.l-hero .ecg polyline { fill: none; stroke: #A7F0E4; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round;
  stroke-dasharray: 1400; stroke-dashoffset: 1400; animation: hp-draw 4.5s ease-in-out infinite; }
.l-eyebrow { display: inline-block; font-size: .74rem; font-weight: 800; letter-spacing: .12em; text-transform: uppercase;
  background: rgba(255,255,255,.16); padding: 6px 14px; border-radius: 999px; }
.l-hero .l-h1 { font-size: 3.1rem; line-height: 1.08; font-weight: 800; letter-spacing: -.03em; margin: 18px 0 14px; color: #fff; padding: 0; max-width: 780px; }
.l-hero .l-h1 .hl { color: #A7F0E4; }
.l-hero p { font-size: 1.1rem; line-height: 1.55; max-width: 720px; opacity: .93; margin: 0 0 22px; }
.l-chips { display: flex; flex-wrap: wrap; gap: 8px; position: relative; z-index: 1; }
.l-chip { font-size: .8rem; font-weight: 700; padding: 6px 13px; border-radius: 999px; background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.25); }
.l-stats { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 14px; margin: 22px 0 8px; }
.l-stat { background: #fff; border: 1px solid #E9EEF4; border-radius: 18px; padding: 18px 20px; box-shadow: 0 1px 3px rgba(18,38,63,.05);
  animation: hp-fade .7s ease both; transition: transform .18s ease, box-shadow .18s ease; }
.l-stat:hover { transform: translateY(-4px); box-shadow: 0 14px 28px rgba(18,38,63,.09); }
.l-stat b { display: block; font-size: 2rem; font-weight: 800; letter-spacing: -.03em; color: #0F6F7C; line-height: 1.1; }
.l-stat span { font-size: .82rem; color: #6B7C93; font-weight: 600; }
.l-title { font-size: 1.7rem; font-weight: 800; letter-spacing: -.02em; color: #12263F; margin: 38px 0 4px; }
.l-sub { color: #6B7C93; font-size: 1rem; margin-bottom: 16px; max-width: 760px; }
.l-grid3 { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 16px; }
.l-grid4 { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 16px; }
.l-card { background: #fff; border: 1px solid #E9EEF4; border-radius: 20px; padding: 22px; height: 100%;
  box-shadow: 0 1px 3px rgba(18,38,63,.05); transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease; }
.l-card:hover { transform: translateY(-5px); box-shadow: 0 18px 34px rgba(18,38,63,.10); border-color: #BFE6DF; }
.l-icon { width: 46px; height: 46px; border-radius: 14px; display: flex; align-items: center; justify-content: center;
  font-size: 1.4rem; background: #E7F6F3; margin-bottom: 12px; animation: hp-float 4s ease-in-out infinite; }
.l-card h3 { font-size: 1.08rem; font-weight: 800; color: #12263F; margin: 0 0 6px; padding: 0; }
.l-card p { color: #4B5D73; font-size: .93rem; line-height: 1.5; margin: 0; }
.l-step { position: relative; }
.l-num { width: 34px; height: 34px; border-radius: 50%; background: linear-gradient(135deg, #0F6F7C, #0F9D8A); color: #fff;
  display: flex; align-items: center; justify-content: center; font-weight: 800; margin-bottom: 12px; box-shadow: 0 6px 14px rgba(15,157,138,.35); }
.l-explore { background: #fff; border: 1px solid #E9EEF4; border-radius: 22px; padding: 26px 28px; box-shadow: 0 1px 3px rgba(18,38,63,.05); margin-top: 8px; }
.l-explore h3 { font-size: 1.35rem; font-weight: 800; color: #12263F; margin: 0 0 2px; padding: 0; }
.l-explore .tag { color: #0F6F7C; font-weight: 700; margin-bottom: 14px; }
.l-explore ul { margin: 0 0 14px; padding-left: 20px; color: #2D4057; line-height: 1.7; }
.l-try { background: #EAF7F5; border: 1px solid #BFE6DF; color: #0B675D; border-radius: 12px; padding: 10px 14px; font-weight: 600; font-size: .92rem; }
.l-gauge { position: relative; height: 18px; border-radius: 999px; margin: 26px 0 10px;
  background: linear-gradient(90deg, #22A06B 0%, #22A06B 28%, #E2A400 38%, #F2711C 58%, #D92D4C 78%, #D92D4C 100%); }
.l-marker { position: absolute; top: -8px; width: 8px; height: 34px; border-radius: 6px; background: #12263F; border: 2px solid #fff;
  box-shadow: 0 4px 10px rgba(18,38,63,.35); transform: translateX(-50%); transition: left .2s ease; }
.l-scale { display: flex; justify-content: space-between; font-size: .75rem; color: #6B7C93; font-weight: 600; }
.l-level { display: inline-block; color: #fff; font-weight: 800; padding: 4px 14px; border-radius: 999px; font-size: .9rem; margin-right: 8px; }
.l-cta { margin-top: 44px; border-radius: 24px; padding: 38px 40px; color: #fff; text-align: center;
  background: linear-gradient(120deg, #0B3B4A 0%, #0F6F7C 60%, #0F9D8A 100%); box-shadow: 0 20px 48px rgba(15,111,124,.25); }
.l-cta h2 { color: #fff; font-size: 1.8rem; font-weight: 800; margin: 0 0 6px; padding: 0; letter-spacing: -.02em; }
.l-cta p { opacity: .9; margin: 0; }
.l-note { background: #FFF8E6; border: 1px solid #F3DFA2; color: #6B5300; border-radius: 14px; padding: 12px 16px; font-size: .86rem; margin-top: 18px; line-height: 1.5; }
button[kind="primary"] { background: linear-gradient(120deg, #0F6F7C, #0F9D8A) !important; border: 0 !important; border-radius: 14px !important;
  font-weight: 800 !important; font-size: 1.05rem !important; padding: .7rem 1.2rem !important; color: #fff !important;
  box-shadow: 0 12px 26px rgba(15,157,138,.35) !important; transition: transform .15s ease, box-shadow .15s ease !important; }
button[kind="primary"]:hover { transform: translateY(-2px); box-shadow: 0 18px 34px rgba(15,157,138,.45) !important; }
@media (max-width: 900px) {
  .l-hero { padding: 34px 24px 40px; } .l-hero .l-h1 { font-size: 2.1rem; }
  .l-stats, .l-grid4 { grid-template-columns: repeat(2, minmax(0,1fr)); } .l-grid3 { grid-template-columns: 1fr; }
}
</style>
"""

ECG = (
    '<svg class="ecg" viewBox="0 0 1200 90" preserveAspectRatio="none" height="70" width="100%">'
    '<polyline points="0,50 180,50 215,50 235,14 260,84 285,50 330,50 520,50 545,50 565,26 590,70 612,50 '
    '700,50 735,50 755,8 782,86 808,50 860,50 1050,50 1075,50 1095,28 1118,66 1140,50 1200,50"/></svg>'
)

PROBLEMS = [
    ("🔥", "Where is pressure highest?",
     "A score combines six scaled measures, including ICU use, waits and staff vacancies. Use it to spot patterns in this simulated dataset, not to judge a real hospital."),
    ("📈", "How did things change?",
     "Compare simulated regions and countries across the pandemic years. The charts show patterns, but they do not explain what caused them."),
    ("♻️", "What might new assumptions show?",
     "Try made-up supply and energy inputs to see possible results. These are examples, not measured savings."),
]

STEPS = [
    ("Choose what to see", "Use the filters on the left to pick a country, region or time period. Leave them blank to see all the data."),
    ("Start with Overview", "Check the summary cards and rankings. They point out patterns worth a closer look."),
    ("Explore one region", "Open Explore a region to see its measures and how they changed over time."),
    ("Try an example", "Use Try a wait-time change or Supply and energy to change pretend values. The results are not real-world forecasts."),
]

AUDIENCE = [
    ("🏥", "Health planners",
     "Spot which regions look most strained and read a plain-words reason for each flag. Use it to decide where to look first."),
    ("📊", "Analysts and students",
     "Practise comparing capacity, staffing and waits, and see how a simple score and model behave on a clear dataset."),
    ("🧩", "Teams with their own data",
     "Open Use your own data in the dashboard sidebar, download the template and upload a CSV. The same scores and flags run on it."),
]

FEATURES = {
    "📊 Overview": (
        "A quick summary of the selected data",
        ["See average strain, waits, ICU use and staff vacancies",
         "Read simple notes about patterns in the data",
         "Rank regions or compare spending and waits"],
        "Pick a ranking measure and change how many regions appear.",
    ),
    "🗺️ Explore a region": (
        "Take a closer look at one region",
        ["Choose a region and see its key measures",
         "Compare six parts of its strain score with the average",
         "Open the review list to see why a region is flagged, and download it"],
        "Choose a region, then compare its bars with the filtered average.",
    ),
    "📈 Pandemic timeline": (
        "Compare country and pandemic-period patterns",
        ["Compare up to four countries",
         "See how waits changed across pandemic periods",
         "Compare the UK with the EU-member average"],
        "Choose two or more countries to draw their lines.",
    ),
    "🦠 Health trends": (
        "Explore health measures by WHO region",
        ["Choose respiratory illness, heart disease, diabetes or cancer",
         "Compare yearly lines across regions",
         "Remember: these measures are simulated"],
        "Choose a measure from the list above the chart.",
    ),
    "🧪 Try a wait-time change": (
        "Try a pretend waiting-time change",
        ["Start with values from one region",
         "Change staffing, beds and other inputs",
         "Compare the model's estimate with the starting estimate"],
        "Try a preset, then look at how the estimate changes.",
    ),
    "♻️ Supply and energy": (
        "Explore supply and energy assumptions",
        ["Change assumed waste, stock and energy values",
         "Compare lower, middle and higher examples",
         "See how the chosen assumptions affect the results"],
        "Change one assumption and see which results move.",
    ),
}

LEVELS = [
    (30, "Low", "#22A06B", "Lower relative score in this dataset. It does not prove a region has spare capacity."),
    (50, "Elevated", "#E2A400", "Some measures are higher. Open the region view to see which ones."),
    (70, "High", "#F2711C", "The app's review line starts at 50. Check the underlying measures before drawing conclusions."),
    (101, "Critical", "#D92D4C", "A very high relative score in this dataset, not a real-world warning."),
]

FAQ = [
    ("Is this real data?",
     "The built-in data is simulated for the hackathon and does not describe real health services. You can upload your own CSV instead, but scores then compare only the regions in your file."),
    ("Can I use my own data?",
     "Yes. Open Use your own data in the dashboard sidebar and download the template. Your file needs at least 10 regions, with rows from 2019 or earlier, 2020 to 2021 and 2023 or later. It is checked before it is scored, and nothing is stored."),
    ("Can I use it to make real decisions?",
     "No. Use it to explore ideas and ask questions. Do not use it to make decisions about patients, staffing or buying supplies."),
    ("How is the strain score worked out?",
     "It combines six measures: ICU use, bed capacity, emergency waits, planned-care waits, staff vacancies and burnout. Each is scaled for this dataset. A higher score means a higher relative score here, not a medical warning."),
    ("What is SDG 12 and why is it here?",
     "It is a UN goal about using resources responsibly. This demo explores whether assumed reductions in waste and energy use could support capacity."),
    ("Where do the supply and energy numbers come from?",
     "The dataset has no inventory, supply or energy records. You choose example values, and the app calculates results from them. They are not measured savings."),
    ("How do I get back to this page?",
     "In the dashboard, choose Back to home at the top of the left-hand menu."),
]


def _level(value: int):
    for limit, name, color, text in LEVELS:
        if value < limit:
            return name, color, text
    return LEVELS[-1][1:]


def _cta(on_open, key: str) -> None:
    left, middle, right = st.columns([1, 1.3, 1])
    with middle:
        st.button("Open the dashboard  →", type="primary", on_click=on_open, width="stretch", key=key)


def render(on_open, stats: dict) -> None:
    st.markdown(LANDING_CSS, unsafe_allow_html=True)

    st.markdown(
        '<div class="l-hero"><span class="l-eyebrow">Health Track · SDG 12 · Hackathon demo</span>'
        '<div class="l-h1">Explore simulated health data and <span class="hl">try what-if changes.</span></div>'
        '<p>Compare waiting times, staffing and hospital capacity across fictional regions. Follow changes over time, '
        'then try example changes in the scenario tools. The health figures are simulated; supply and energy results '
        'use assumptions you can change. You can also upload your own CSV and run the same checks on it.</p>'
        '<div class="l-chips"><span class="l-chip">Synthetic demo data</span><span class="l-chip">Upload your own CSV</span>'
        '<span class="l-chip">Interactive</span><span class="l-chip">No sign-in needed</span></div>' + ECG + '</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    _cta(on_open, "cta_top")
    st.markdown(
        '<div style="text-align:center;color:#6B7C93;font-size:.85rem;margin-top:-4px">'
        '<b>Start here:</b> Open Overview to spot a pattern, Explore a region to inspect one region, '
        'then use Try a wait-time change to explore a made-up example.</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="l-stats">'
        f'<div class="l-stat"><b>{stats["regions"]}</b><span>simulated health regions</span></div>'
        f'<div class="l-stat"><b>{stats["years"]}</b><span>of quarterly data</span></div>'
        f'<div class="l-stat"><b>{stats["high_strain"]}</b><span>regions above the demo review line</span></div>'
        f'<div class="l-stat"><b>{stats["people_m"]:,.0f} M</b><span>population represented in the scenario</span></div></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="l-title">What it helps you answer</div>'
                '<div class="l-sub">Three plain questions, one place to explore them.</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="l-grid3">' + "".join(
            f'<div class="l-card"><div class="l-icon">{icon}</div><h3>{title}</h3><p>{text}</p></div>'
            for icon, title, text in PROBLEMS) + '</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="l-title">Who it is for</div>'
                '<div class="l-sub">A screening tool for asking better questions, not for making final decisions.</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="l-grid3">' + "".join(
            f'<div class="l-card"><div class="l-icon">{icon}</div><h3>{title}</h3><p>{text}</p></div>'
            for icon, title, text in AUDIENCE) + '</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="l-title">How to use it in four steps</div>'
                '<div class="l-sub">No training needed. Everything updates as you click.</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="l-grid4">' + "".join(
            f'<div class="l-card l-step"><div class="l-num">{i}</div><h3>{title}</h3><p>{text}</p></div>'
            for i, (title, text) in enumerate(STEPS, 1)) + '</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="l-title">Take a tour of what is inside</div>'
                '<div class="l-sub">Pick a section to see what you can do there.</div>', unsafe_allow_html=True)
    sections = list(FEATURES)
    if st.session_state.get("landing_tour") not in sections:
        st.session_state["landing_tour"] = sections[0]
    choice = st.radio("Section", sections, horizontal=True, label_visibility="collapsed", key="landing_tour")
    tagline, bullets, tryit = FEATURES[choice]
    st.markdown(
        f'<div class="l-explore"><h3>{choice}</h3><div class="tag">{tagline}</div><ul>'
        + "".join(f"<li>{b}</li>" for b in bullets)
        + f'</ul><div class="l-try"><b>Try this:</b> {tryit}</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="l-title">What does the score mean?</div>'
                '<div class="l-sub">Move the slider to see the guide used in this demo. It is only a comparison for this simulated dataset.</div>', unsafe_allow_html=True)
    value = st.slider("Strain score", 0, 100, 42, key="landing_strain", label_visibility="collapsed")
    name, color, meaning = _level(value)
    st.markdown(
        f'<div class="l-explore"><div class="l-gauge"><div class="l-marker" style="left:{value}%"></div></div>'
        '<div class="l-scale"><span>0 · lower relative score</span><span>50 · demo review line</span><span>100 · higher relative score</span></div>'
        f'<div style="margin-top:14px;font-size:1.05rem;color:#12263F"><span class="l-level" style="background:{color}">{name}</span>'
        f'<b>{value} / 100.</b> {meaning}</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="l-title">Quick answers</div>', unsafe_allow_html=True)
    for question, answer in FAQ:
        with st.expander(question):
            st.write(answer)

    st.markdown(
        '<div class="l-cta"><h2>Ready to explore?</h2>'
        '<p>Start with Overview, inspect a region, and treat every result as a prompt for questions.</p></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    _cta(on_open, "cta_bottom")
    st.markdown(
        '<div class="l-note"><b>Please note:</b> HealthPulse AI is a hackathon demonstration tool. The performance data is '
        'synthetic and the scenarios are illustrative. It is not meant to direct real clinical or procurement decisions.</div>',
        unsafe_allow_html=True,
    )
