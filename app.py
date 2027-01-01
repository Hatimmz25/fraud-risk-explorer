import numpy as np
import pandas as pd
import streamlit as st
from interpret.glassbox import ExplainableBoostingClassifier

st.set_page_config(page_title="Fraud Risk Explorer", layout="wide")
FEATURES = ["Balance transferred", "New recipient", "Transfers in last hour"]


@st.cache_resource
def train():
    rng = np.random.default_rng(42)
    share = rng.uniform(0, 1, 3000)
    new = rng.binomial(1, 0.35, 3000)
    count = rng.integers(0, 11, 3000)
    frame = pd.DataFrame(dict(zip(FEATURES, [share, new, count])))
    logits = -5 + 3 * (share > 0.85) + 2 * new + 2.5 * (count >= 6)
    labels = rng.binomial(1, 1 / (1 + np.exp(-logits)))
    return ExplainableBoostingClassifier(
        interactions=0, outer_bags=4, n_jobs=1, random_state=42
    ).fit(frame, labels)


st.html("""
<style>
.block-container{max-width:1190px;padding:4rem 4% 2rem}
[data-testid="stHeader"]{background:transparent}
[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stVerticalBlock"][style*="border: 1px"]{background:white;border-radius:18px!important}
.hero{background:#102c40;color:white;border-radius:20px;padding:26px 32px;position:relative;overflow:hidden}
.hero:before{content:"";position:absolute;right:-90px;top:-170px;width:440px;height:440px;border-radius:50%;background:repeating-radial-gradient(circle,#4bd5bf55 0 1px,transparent 2px 15px);transform:scaleX(1.3)}
.hero h1{color:white;font-size:clamp(26px,4vw,38px);letter-spacing:-1.3px;padding:7px 0;position:relative}
.hero small,.tag{color:#7de0ca;font-size:11px;letter-spacing:2px;font-weight:750}
.hero div{color:#d5e4ed;position:relative;font-size:15px}
.tag{color:#08766a}
.track{height:9px;background:#e7eef2;border-radius:10px;overflow:hidden;position:relative}
.track i{height:100%;display:block;border-radius:10px}
.pair{display:flex;justify-content:space-between;gap:10px;font-size:14px;margin:7px 0}
.effect{margin:14px 0}
.effect .track:after{content:"";position:absolute;left:50%;width:1px;height:100%;background:#64798b}
.effect i{position:absolute}
[data-testid="stMetricValue"]{font-weight:700;letter-spacing:-1px;font-size:clamp(21px,2.6vw,34px)}
button[kind="secondary"]{background:white;border-radius:12px}
</style>
<section class="hero"><small>TRANSFER SIMULATOR　 /　 SYNTHETIC DATA</small>
<h1>Fraud Risk Explorer</h1><div>Try a scenario or edit a transfer to see how each detail changes the score.</div></section>
""")

def preset(amount, new, count):
    st.session_state.update(balance=1000., amount=amount, new=new, count=count)

if "balance" not in st.session_state:
    preset(150., False, 1)

for col, (label, values) in zip(st.columns(3), [
    ("Routine transfer", (150., False, 1)),
    ("New recipient", (150., True, 1)),
    ("Large, frequent transfers", (950., True, 8)),
]):
    col.button(label, on_click=preset, args=values, width="stretch")

left, right = st.columns([5, 6], gap="medium")
with left.container(border=True):
    st.html('<div class="tag">01　 /　 INPUTS</div>')
    st.subheader("Transfer details")
    balance = st.number_input("Starting balance ($)", 0.01, 1e9, key="balance")
    amount = st.number_input("Transfer amount ($)", 0.01, 1e9, key="amount")
    share = amount / balance
    if share <= 1:
        st.html(f'<div class="pair">Balance used <b>{share:.1%}</b></div>'
                f'<div class="track"><i style="width:{share:.4%};background:#4179ac"></i></div>')
    st.divider()
    new = st.checkbox("First transfer to this recipient", key="new")
    count = st.slider("Prior transfers in the last hour", 0, 10, key="count")
    st.caption("Use fictional values only. This demo cannot verify or block payments.")

if share > 1:
    right.warning("The transfer exceeds the starting balance. Lower the amount or increase the balance.")
    st.stop()

model = train()
row = pd.DataFrame([[share, int(new), count]], columns=FEATURES)
score = model.predict_proba(row)[0, 1]
effects = model.eval_terms(row)[0]
with right.container(border=True):
    st.html('<div class="tag">02　 /　 MODEL OUTPUT</div>')
    a, b = st.columns(2)
    a.metric("Synthetic risk score", f"{score:.1%}")
    b.metric("Balance remaining", f"${balance - amount:,.2f}")
    st.html(f'<div class="track"><i style="width:{score:.4%};background:#08766a"></i></div>'
            '<div class="pair"><span>0%</span><span>100%</span></div>')
    st.subheader("What shapes the score?")
    st.caption("Bars show each input’s contribution to the model’s log-odds.")
    bars = ""
    for name, value in zip(FEATURES, effects):
        width = abs(value) * 50 / max(3., max(abs(effects)))
        color = "#08766a" if value < 0 else "#bb4927"
        start = 50 - width if value < 0 else 50
        bars += (f'<div class="effect"><div class="pair">{name}<b style="color:{color}">{value:+.3f}</b></div>'
                 f'<div class="track"><i style="background:{color};width:{width}%;left:{start}%"></i></div></div>')
    st.html('<div>'+bars+'<div class="pair"><b style="color:#08766a">← Lowers score</b>'
            '<b style="color:#bb4927">Raises score →</b></div></div>')
    with st.expander("How the model works"):
        st.write("An Explainable Boosting Machine learns from 3,000 simulated transfers. "
                 "The simulation increases risk above 85% of balance, for a new recipient, "
                 "and at six or more prior transfers. The score is not a real fraud rate.")
        st.write(f"Baseline log-odds {model.intercept_[0]:.3f} plus the contributions give "
                 f"{model.intercept_[0] + effects.sum():.3f}. A sigmoid converts this to the score.")
