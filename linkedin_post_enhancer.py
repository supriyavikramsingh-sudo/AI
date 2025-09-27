# linkedin_post_enhancer.py
# Streamlit app to enhance LinkedIn posts
# Author: ChatGPT
# Created: 2025-09-26 06:48:09
# Usage: streamlit run linkedin_post_enhancer.py

import streamlit as st
import re
import textwrap
import random
from collections import Counter

# -----------------------------
# Utilities
# -----------------------------

STOPWORDS = set("""a an the and or but if then else when while at by for with about against between into through during before after above
below to from up down in out on off over under again further then once here there all any both each few more most other some such no nor not
only own same so than too very s t can will just don don should now i me my myself we our ours ourselves you your yours yourself yourselves he him his himself
she her hers herself it its itself they them their theirs themselves what which who whom this that these those am is are was were be been being have has had having do does did doing
because until of as until very via also into onto within without across per we're you're they're i'm it's shouldn't couldn't wouldn't doesn't didn't isn't aren't wasn't weren't won't can't
""".split())

EMOJI_BANK = [
    "💡","🔥","✨","🚀","🎯","🧠","📈","🔍","🛠️","✅","📣","🤝","🧩","💬","📝","🌟","⏱️","🔗","📌","⚡"
]

CTA_BANK = {
    "general": [
        "If this was helpful, drop a ❤️ and share with a friend.",
        "Curious what you think—what would you add?",
        "Want the template? Comment ‘TEMPLATE’ and I’ll DM it.",
        "Save this for your next post and tag me when you use it!"
    ],
    "job_search": [
        "Hiring managers/recruiters: open to a quick chat—DMs are open.",
        "If your team is scaling, I’d love to connect.",
        "Know a team I should talk to? I’d appreciate an intro."
    ],
    "product_launch": [
        "Try it and tell me what breaks—feedback welcome.",
        "Early users: we’re listening. What should we build next?"
    ]
}

HOOK_PATTERNS = {
    "Question": lambda kw: f"What if {kw} was 10x easier?",
    "Contrarian": lambda kw: f"{kw.title()} won’t grow your reach. This will.",
    "Number": lambda kw: f"7 ways to {kw} without sounding salesy.",
    "Story": lambda kw: f"I messed up my {kw}—here’s what fixed it.",
    "HowTo": lambda kw: f"How to {kw} in 3 steps (that actually work).",
    "HotTake": lambda kw: f"Unpopular opinion: You don’t need more {kw}, you need clarity."
}

def extract_keywords(text, top_k=5):
    # very simple keyword extractor
    words = re.findall(r"[A-Za-z][A-Za-z\-]+", text.lower())
    words = [w for w in words if w not in STOPWORDS and len(w) > 2]
    freq = Counter(words)
    return [w for w,_ in freq.most_common(top_k)] or ["growth"]

def generate_hashtags(text, n=5, style="default"):
    kws = extract_keywords(text, top_k=8)
    base = []
    for w in kws:
        tag = re.sub(r"[^A-Za-z0-9]", "", w.title())
        base.append(f"#{tag}")
    # add a few generic LinkedIn tags
    generic = ["#LinkedIn", "#Career", "#ProductManagement", "#SaaS", "#AI", "#Hiring", "#Startups"]
    # mix & trim
    pool = base + random.sample(generic, k=min(4, len(generic)))
    seen, deduped = set(), []
    for t in pool:
        if t.lower() not in seen:
            seen.add(t.lower())
            deduped.append(t)
    return deduped[:n]

def sprinkle_emojis(text, density=0.1):
    if density <= 0: return text
    tokens = text.split()
    insert_every = max(6, int(1/density)*10) if density < 0.15 else 6
    out = []
    for i, tok in enumerate(tokens):
        out.append(tok)
        if (i+1) % insert_every == 0:
            out.append(random.choice(EMOJI_BANK))
    return " ".join(out)

def format_bullets(lines):
    cleaned = [re.sub(r"^[-•\s]+", "", l).strip() for l in lines if l.strip()]
    return "\n".join([f"• {l}" for l in cleaned])

def hard_wrap(text, width=88):
    return "\n".join(textwrap.fill(p, width) for p in text.split("\n"))

def craft_body(text, goal, tone, style):
    # lightweight transformer based on tone & style
    lines = [l.strip() for l in text.strip().split("\n") if l.strip()]
    body = " ".join(lines)

    if tone == "Professional":
        body = re.sub(r"\b(I|we|you)\b", lambda m: m.group(0).lower(), body)
        body = re.sub(r"!+", ".", body)
    elif tone == "Witty":
        body += " (yes, my caffeine did most of the heavy lifting)."
    elif tone == "Friendly":
        body = "Let’s keep it real—" + body

    if style == "Bulleted":
        chunks = re.split(r"(?<=[.!?])\s+", body)
        body = format_bullets(chunks)
    elif style == "Steps":
        chunks = [c for c in re.split(r"(?<=[.!?])\s+", body) if c]
        body = "\n".join([f"{i+1}. {c}" for i, c in enumerate(chunks[:6])])

    if goal == "Hiring":
        body += "\n\nIf you're hiring or know a relevant role, I'd love to connect."
    elif goal == "Product Launch":
        body += "\n\nBuilt with user feedback from day 1; shipping weekly updates."
    elif goal == "Thought Leadership":
        body += "\n\nBookmark this if you're exploring this topic."

    return body.strip()

def craft_hook(text, hook_style):
    kw = extract_keywords(text, top_k=1)[0]
    fn = HOOK_PATTERNS.get(hook_style, HOOK_PATTERNS["Question"])
    hook = fn(kw)
    return hook

def craft_cta(goal):
    key = "general"
    if goal == "Hiring": key = "job_search"
    elif goal == "Product Launch": key = "product_launch"
    return random.choice(CTA_BANK.get(key, CTA_BANK["general"]))

def enforce_length(text, target_words):
    words = text.split()
    if len(words) <= target_words: return text
    trimmed = " ".join(words[:target_words])
    if not trimmed.endswith(('.', '!', '?')):
        trimmed += "…"
    return trimmed

def stats(text):
    words = len(text.split())
    chars = len(text)
    read_min = max(1, int(words/200)+1)
    return words, chars, read_min

def make_post(raw, goal, tone, style, hook_style, emoji_density, hashtag_n, target_len):
    hook = craft_hook(raw, hook_style)
    body = craft_body(raw, goal, tone, style)
    body = enforce_length(body, target_len)
    body = sprinkle_emojis(body, emoji_density)
    tags = " ".join(generate_hashtags(raw + " " + body, n=hashtag_n))
    cta = craft_cta(goal)
    post = f"{hook}\n\n{body}\n\n{cta}\n\n{tags}".strip()
    return post

# -----------------------------
# Streamlit UI
# -----------------------------

st.set_page_config(page_title="LinkedIn Post Enhancer", page_icon="🚀", layout="wide")

st.title("🚀 LinkedIn Post Enhancer")
st.caption("Turn rough notes into scroll-stopping LinkedIn posts—hooks, structure, hashtags, and CTAs included.")

with st.sidebar:
    st.header("Controls")
    tone = st.selectbox("Tone", ["Professional", "Friendly", "Witty", "Direct"], index=0)
    style = st.selectbox("Style", ["Paragraph", "Bulleted", "Steps"], index=0)
    goal = st.selectbox("Goal", ["Thought Leadership", "Product Launch", "Hiring", "Personal Update"], index=0)
    hook_style = st.selectbox("Hook style", list(HOOK_PATTERNS.keys()), index=0)
    emoji_density = st.slider("Emoji sprinkle (more → more emojis)", 0.0, 0.5, 0.08, 0.01)
    hashtag_n = st.slider("Hashtag count", 0, 10, 5, 1)
    target_len = st.slider("Target body length (words)", 60, 300, 140, 10)
    variants = st.slider("Variations (A/B)", 1, 3, 2, 1)

    st.markdown("---")
    st.caption("Tip: keep hashtags 3–6, and avoid overly brand-heavy tags.")

col1, col2 = st.columns([1,1])

with col1:
    raw = st.text_area("Paste your rough notes / draft post:", height=260, placeholder="Paste bullets, ramblings, or a rough draft…\nE.g. Launched a small AI agent to help PMs write better error messages. Learned three things: …")
    enhance = st.button("✨ Enhance Post(s)", type="primary")

with col2:
    st.subheader("Quality Checks")
    if raw.strip():
        w = len(raw.split())
        c = len(raw)
        st.write(f"Words: **{w}** · Characters: **{c}**")
        kw = ", ".join(extract_keywords(raw, top_k=6))
        st.write(f"Detected keywords: {kw}")
        if w < 40:
            st.warning("Very short draft—consider adding 1–2 examples or outcomes.")
        if w > 400:
            st.info("Long draft—A/B outputs will trim to your target length.")
    else:
        st.info("Paste some text to see live analysis.")

st.markdown("---")


def show_post(label, text_value):
    w, c, rm = stats(text_value)
    st.markdown(f"### {label}")
    st.text_area("", value=text_value, height=260, key=f"ta_{label}")
    st.write(f"Words: **{w}** · Characters: **{c}** · Est. read: **{rm} min**")
    st.download_button(label=f"Download {label}.txt", data=text_value, file_name=f"{label.replace(' ','_').lower()}.txt")


if enhance and raw.strip():
    st.success("Generated ✨")
    posts = []
    for i in range(variants):
        # randomize hook & CTA a bit for each variant
        hook_pick = random.choice(list(HOOK_PATTERNS.keys()))
        post = make_post(raw, goal, tone, style, hook_pick, emoji_density, hashtag_n, target_len)
        posts.append((f"Version {chr(ord('A') + i)}", post))

    colA, colB, colC = st.columns(3)
    cols = [colA, colB, colC]
    for idx, (label, txt) in enumerate(posts):
        with cols[idx]:
            show_post(label, txt)

    st.markdown("---")
    st.subheader("Hashtag ideas")
    ideas = generate_hashtags(" ".join(p for _, p in posts), n=min(10, hashtag_n+5))
    st.write(" ".join(ideas))

else:
    st.caption("Click **Enhance Post(s)** to generate polished drafts.")


st.markdown("\n---\nMade with ❤️ in Streamlit. Save this app and run: `streamlit run linkedin_post_enhancer.py`")
