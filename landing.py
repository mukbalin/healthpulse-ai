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
    ("🔥", "Where is the pressure?",
     "One strain score from 0 to 100 combines ICU load, bed shortages, ER delays, waiting lists, staff vacancies and burnout, "
     "so you can spot struggling regions at a glance."),
    ("📈", "How well did regions recover?",
     "Compare regions and countries before, during and after the pandemic to see who bounced back and who is still behind."),
    ("♻️", "Where are supplies wasted?",
     "SDG 12: estimate how much medical supply waste and energy use could be cut, and how those savings could pay for extra hospital beds."),
]

STEPS = [
    ("Pick who to look at", "Use the filters on the left to choose regions, countries or a time period. Leave them empty to see everything."),
    ("Read the key findings", "The Overview opens with findings in plain language, each with a suggested next action."),
    ("Explore the tabs", "Compare regions, check pandemic recovery and disease trends. Hover over any chart to see exact numbers."),
    ("Try a what-if", "In Scenario lab and SDG 12, move the sliders to test changes to staffing, beds, waste and energy."),
]

FEATURES = {
    "📊 Overview": (
        "The big picture on one screen",
        ["See the headline numbers for strain, waiting times, ICU use and staffing",
         "Read key findings with a suggested next action",
         "Rank the most strained regions and spot patterns in spending"],
        "Look for the red bars in the ranking. Those are the regions in most trouble.",
    ),
    "🗺️ Compare regions": (
        "Look closely at one region",
        ["Pick any region and see what is driving its strain",
         "Follow its quarterly timeline through the pandemic",
         "Open the flagged list of regions to review and download it"],
        "Pick a region and compare its bars with the average of all regions.",
    ),
    "📈 Pandemic recovery": (
        "Who bounced back, and who did not",
        ["Compare up to four countries side by side",
         "See how waiting times changed from the peak to now",
         "Check which regions recovered the most"],
        "Compare the United Kingdom with Germany and France.",
    ),
    "🦠 Disease trends": (
        "How illness is changing over time",
        ["Track respiratory illness, heart disease, diabetes and cancer",
         "See each WHO region as its own line",
         "Switch measures to see which regions are rising fastest"],
        "Change the measure and watch which line climbs highest.",
    ),
    "🧪 Scenario lab": (
        "Test a change before imagining it",
        ["Change staffing, beds and spending with sliders",
         "See the predicted waiting time before and after",
         "Use quick presets such as Balanced improvement"],
        "Click Staffing reinforcement and watch the predicted wait change.",
    ),
    "♻️ SDG 12: Supply & waste": (
        "Less waste, more capacity",
        ["Estimate waste and energy savings from simple assumptions",
         "See how many extra beds the savings could fund",
         "Compare cautious, base and optimistic cases"],
        "Raise Waste reduction achieved and watch the extra beds grow.",
    ),
}

LEVELS = [
    (30, "Low", "#22A06B", "Comfortable. The system has room to absorb extra demand."),
    (50, "Elevated", "#E2A400", "Watch closely. Some measures are getting stretched."),
    (70, "High", "#F2711C", "Under real pressure. These regions are flagged for action."),
    (101, "Critical", "#D92D4C", "Severely stretched. This needs urgent attention."),
]

FAQ = [
    ("Is this real data?",
     "No. It uses the synthetic dataset supplied for the hackathon. Patterns are illustrative and do not describe real health services."),
    ("Can I use it to make real decisions?",
     "No. It is a demonstration tool meant to prompt questions and further investigation, not to direct clinical or procurement decisions."),
    ("How is the strain score worked out?",
     "It is the average of six measures (ICU occupancy, bed shortage, ER 4-hour delays, elective waiting time, staff vacancies and burnout), each scaled from 0 to 100."),
    ("What is SDG 12 and why is it here?",
     "Sustainable Development Goal 12 is about responsible consumption and production. Here it means less medical supply waste, less unnecessary buying, lower energy use and more capacity for patients."),
    ("Where do the supply and energy numbers come from?",
     "The dataset has no inventory or energy records, so those figures come from assumptions you can change. They are shown as cautious, base and optimistic cases, not observed savings."),
    ("How do I get back to this page?",
     "Use the Back to home button at the top of the sidebar inside the dashboard."),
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
        '<div class="l-h1">See which health regions are under pressure, and <span class="hl">what could help.</span></div>'
        '<p>HealthPulse AI brings hospital capacity, waiting times, staffing and supply data into one clear, interactive '
        'dashboard. Find where strain is highest, how regions recovered after the pandemic, and what could change if you '
        'adjust staffing, beds or supply waste.</p>'
        '<div class="l-chips"><span class="l-chip">Synthetic data</span><span class="l-chip">Interactive</span>'
        '<span class="l-chip">No sign-in needed</span></div>' + ECG + '</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    _cta(on_open, "cta_top")
    st.markdown(
        '<div style="text-align:center;color:#6B7C93;font-size:.85rem;margin-top:-4px">'
        'Takes about a minute to learn. Scroll down for a quick guide.</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="l-stats">'
        f'<div class="l-stat"><b>{stats["regions"]}</b><span>simulated health regions</span></div>'
        f'<div class="l-stat"><b>{stats["years"]}</b><span>of quarterly data</span></div>'
        f'<div class="l-stat"><b>{stats["high_strain"]}</b><span>regions above the strain threshold</span></div>'
        f'<div class="l-stat"><b>{stats["people_m"]:,.0f} M</b><span>people covered (simulated)</span></div></div>',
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
    choice = st.radio("Section", list(FEATURES), horizontal=True, label_visibility="collapsed", key="landing_tour")
    tagline, bullets, tryit = FEATURES[choice]
    st.markdown(
        f'<div class="l-explore"><h3>{choice}</h3><div class="tag">{tagline}</div><ul>'
        + "".join(f"<li>{b}</li>" for b in bullets)
        + f'</ul><div class="l-try"><b>Try this:</b> {tryit}</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="l-title">Read the strain score in ten seconds</div>'
                '<div class="l-sub">Drag the slider to see what each score means.</div>', unsafe_allow_html=True)
    value = st.slider("Strain score", 0, 100, 42, key="landing_strain", label_visibility="collapsed")
    name, color, meaning = _level(value)
    st.markdown(
        f'<div class="l-explore"><div class="l-gauge"><div class="l-marker" style="left:{value}%"></div></div>'
        '<div class="l-scale"><span>0 · calm</span><span>50 · threshold</span><span>100 · overloaded</span></div>'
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
        '<p>Start with the Key findings on the Overview, then follow whatever looks interesting.</p></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    _cta(on_open, "cta_bottom")
    st.markdown(
        '<div class="l-note"><b>Please note:</b> HealthPulse AI is a hackathon demonstration tool. The performance data is '
        'synthetic and the scenarios are illustrative. It is not meant to direct real clinical or procurement decisions.</div>',
        unsafe_allow_html=True,
    )
