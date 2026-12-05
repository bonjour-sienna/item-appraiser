"""🗡️ 편의점 전설의 아이템 감정소 — Streamlit 화면

체인(LCEL)은 main.py에 있는 것을 그대로 가져다 씁니다.
화면만 터미널 → 웹으로 바뀌었을 뿐, invoke / batch / stream 사용법은 같습니다.

실행: .venv/bin/streamlit run app.py
"""
import html
import os

import streamlit as st
from dotenv import load_dotenv

st.set_page_config(page_title="아이템 감정소", page_icon="🗡️", layout="centered")

# 키가 없으면 빈 화면 대신 안내를 보여 줍니다. (main.py를 불러오기 전에 확인)
load_dotenv()
if not os.getenv("ANTHROPIC_API_KEY"):
    st.error(
        "ANTHROPIC_API_KEY가 설정되지 않았습니다. "
        "로컬은 .env 파일에, Vercel은 프로젝트 환경변수에 등록한 뒤 다시 실행(배포)하세요."
    )
    st.stop()

from main import full_chain, merchant_chain  # noqa: E402

# ── 등급별 색상/라벨 ─────────────────────────────────────────────────────
RARITY = {
    "Mythic": {"key": "mythic", "color": "#ff4fd8", "glow": "rgba(255,79,216,.55)"},
    "Legendary": {"key": "legendary", "color": "#ffb627", "glow": "rgba(255,182,39,.55)"},
    "Rare": {"key": "rare", "color": "#4fb3ff", "glow": "rgba(79,179,255,.45)"},
    "Common": {"key": "common", "color": "#b8b8c8", "glow": "rgba(184,184,200,.25)"},
}


def rarity_of(item: dict) -> dict:
    for name, info in RARITY.items():
        if name in item["rarity"]:
            return info
    return RARITY["Common"]


# ── 화려한 CSS ─────────────────────────────────────────────────────────
st.html(
    """
<link href="https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700;900&family=Gowun+Batang:wght@400;700&display=swap" rel="stylesheet">
<style>
.stApp {
  background:
    radial-gradient(ellipse at 20% 0%, rgba(120,60,200,.35), transparent 55%),
    radial-gradient(ellipse at 80% 100%, rgba(255,150,40,.18), transparent 55%),
    linear-gradient(180deg, #0d0a1f 0%, #150f2e 60%, #0a0716 100%);
  color: #efe6ff;
}
/* 반짝이는 별 배경 */
.stApp::before {
  content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 0;
  background-image:
    radial-gradient(1.5px 1.5px at 10% 20%, #fff, transparent),
    radial-gradient(1px 1px at 30% 70%, #ffd, transparent),
    radial-gradient(1.5px 1.5px at 55% 35%, #fff, transparent),
    radial-gradient(1px 1px at 75% 15%, #cdf, transparent),
    radial-gradient(1.5px 1.5px at 90% 60%, #fff, transparent),
    radial-gradient(1px 1px at 45% 90%, #fdc, transparent);
  animation: twinkle 4s ease-in-out infinite alternate;
}
@keyframes twinkle { from { opacity: .35 } to { opacity: 1 } }
header[data-testid="stHeader"] { background: transparent; }
html, body, .stApp, .stMarkdown, p { font-family: 'Gowun Batang', serif; }

.hero { text-align: center; margin: .5rem 0 1.5rem; }
.hero h1 {
  font-family: 'Cinzel Decorative', 'Gowun Batang', serif; font-weight: 900;
  font-size: 2.4rem; line-height: 1.25; margin: 0;
  background: linear-gradient(90deg, #ffe08a, #ffb627, #ff7ad9, #9d7bff, #ffe08a);
  background-size: 300% 100%;
  -webkit-background-clip: text; background-clip: text; color: transparent;
  animation: shine 6s linear infinite;
  filter: drop-shadow(0 0 12px rgba(255,182,39,.35));
}
.hero p { color: #c9b8f0; margin-top: .4rem; letter-spacing: .05em; }
@keyframes shine { to { background-position: 300% 0 } }

/* 아이템 카드 (st.container key="card_<등급>_<번호>") */
div[class*="st-key-card_"] {
  position: relative; border-radius: 18px; padding: 1.3rem 1.4rem 1rem;
  background: linear-gradient(160deg, rgba(40,28,80,.92), rgba(18,12,38,.95));
  border: 2px solid var(--c); box-shadow: 0 0 24px var(--g), inset 0 0 30px rgba(255,255,255,.03);
  animation: rise .6s ease-out both;
}
@keyframes rise { from { opacity: 0; transform: translateY(16px) scale(.98) } to { opacity: 1; transform: none } }
div[class*="st-key-card_common"]    { --c: #b8b8c8; --g: rgba(184,184,200,.25); }
div[class*="st-key-card_rare"]      { --c: #4fb3ff; --g: rgba(79,179,255,.45); }
div[class*="st-key-card_legendary"] { --c: #ffb627; --g: rgba(255,182,39,.55); animation: rise .6s ease-out both, pulse 2.4s ease-in-out infinite; }
div[class*="st-key-card_mythic"]    { --c: #ff4fd8; --g: rgba(255,79,216,.55); animation: rise .6s ease-out both, rainbow 3s linear infinite; }
@keyframes pulse { 50% { box-shadow: 0 0 44px var(--g), inset 0 0 30px rgba(255,255,255,.05) } }
@keyframes rainbow {
  0%   { border-color: #ff4fd8; box-shadow: 0 0 34px rgba(255,79,216,.6) }
  33%  { border-color: #4fb3ff; box-shadow: 0 0 34px rgba(79,179,255,.6) }
  66%  { border-color: #ffe08a; box-shadow: 0 0 34px rgba(255,224,138,.6) }
  100% { border-color: #ff4fd8; box-shadow: 0 0 34px rgba(255,79,216,.6) }
}

.badge {
  display: inline-block; padding: .2rem .75rem; border-radius: 999px; font-size: .85rem;
  border: 1px solid var(--c); color: var(--c); background: rgba(0,0,0,.25); font-weight: 700;
}
.item-name {
  font-size: 1.55rem; font-weight: 700; margin: .55rem 0 .15rem; color: #fff;
  text-shadow: 0 0 14px var(--g);
}
.origin { color: #a998d6; font-size: .9rem; }
.fx-group { margin: .9rem 0 .2rem; font-weight: 700; font-size: .9rem; letter-spacing: .03em; }
.fx-group.buff { color: #7dffb0; }
.fx-group.debuff { color: #ff8f8f; }
.fx { margin: .3rem 0 .55rem; }
.stat-row { display: flex; align-items: center; gap: .6rem; font-size: .92rem; }
.stat-row .lbl { width: 9.5rem; color: #efe6ff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.bar { flex: 1; height: 10px; border-radius: 6px; background: rgba(255,255,255,.08); overflow: hidden; }
.bar > span { display: block; height: 100%; border-radius: 6px; animation: grow 1.2s ease-out both; }
.bar.buff > span { background: linear-gradient(90deg, #2ecf8a, #b6ff6b); }
.bar.debuff > span { background: linear-gradient(90deg, #ff4f6d, #ffb627); }
@keyframes grow { from { width: 0 !important } }
.stat-row .num { width: 2.8rem; text-align: right; font-weight: 700; color: #fff; }
.fx .why { color: #a998d6; font-size: .8rem; margin: .1rem 0 0 .1rem; line-height: 1.45; }
.fx-note { color: #7f72a8; font-size: .75rem; margin-top: .3rem; }
.effect { margin: .5rem 0 .2rem; padding: .5rem .75rem; border-radius: 10px;
  background: rgba(157,123,255,.12); border-left: 3px solid #9d7bff; font-size: .92rem; }
.lore { margin: .8rem 0; font-style: italic; color: #e6dcff; line-height: 1.7;
  padding: .7rem .9rem; border-radius: 10px; background: rgba(255,224,138,.06);
  border: 1px dashed rgba(255,224,138,.3); }
.merchant-label { color: #ffd27a; font-weight: 700; margin-top: .4rem; }
div[class*="st-key-card_"] [data-testid="stMarkdownContainer"] p { color: #fff3d6; }

/* 사이드바 */
section[data-testid="stSidebar"] { background: rgba(15,10,32,.92); border-right: 1px solid rgba(157,123,255,.25); }
.inv { display: flex; justify-content: space-between; padding: .3rem .1rem; border-bottom: 1px solid rgba(255,255,255,.06); }

/* 입력창 */
/* 라이트/다크 테마와 상관없이 항상 어두운 배경 + 밝은 글자 */
[data-testid="stChatInput"] textarea {
  font-family: 'Gowun Batang', serif;
  color: #fff3d6 !important; caret-color: #ffb627 !important;
  -webkit-text-fill-color: #fff3d6 !important;
}
[data-testid="stChatInput"] textarea::placeholder { color: #a998d6 !important; -webkit-text-fill-color: #a998d6 !important; }
[data-testid="stChatInput"] > div { background: #1e1640 !important; border: 1px solid rgba(255,182,39,.5) !important; box-shadow: 0 0 18px rgba(255,182,39,.2); }
</style>
""",
)

st.html(
    """
<div class="hero">
  <h1>⚔️ Item Appraiser ⚔️</h1>
  <p>✦ 편의점 전설의 아이템 감정소 ✦<br>평범한 편의점 음식을 판타지 RPG 전설 아이템으로 감정해 드립니다</p>
</div>
""",
)

if "history" not in st.session_state:
    st.session_state.history = []


def effect_rows(effects: list[dict], kind: str, title: str) -> str:
    """버프(얻는 것) 또는 디버프(치르는 대가)를 막대와 근거 한 줄로 그립니다."""
    e = html.escape
    rows = [fx for fx in effects if fx["kind"] == kind]
    if not rows:
        return ""
    body = "".join(
        f'<div class="fx"><div class="stat-row">'
        f'<span class="lbl">{e(fx["emoji"])} {e(fx["name"])}</span>'
        f'<div class="bar {kind}"><span style="width:{max(3, fx["power"])}%"></span></div>'
        f'<span class="num">{fx["power"]}</span></div>'
        f'<div class="why">{e(fx["reason"])}</div></div>'
        for fx in sorted(rows, key=lambda fx: -fx["power"])
    )
    return f'<div class="fx-group {kind}">{title}</div>{body}'


def show_card(idx: int, item: dict, pitch: str | None = None) -> str:
    """카드를 그립니다. pitch가 없으면 상인 대사를 stream으로 실시간 생성해 돌려줍니다."""
    r = rarity_of(item)
    effects = item["stats"]["effects"]
    e = html.escape  # LLM이 만든 글자를 HTML에 넣을 때는 이스케이프
    name = item["name"].strip("'‘’\" ")

    with st.container(key=f"card_{r['key']}_{idx}"):
        st.html(
            f"""
<span class="badge">{e(item['rarity'])}</span>
<div class="item-name">{e(name)}</div>
<div class="origin">🍙 원재료 · {e(item['food'])}</div>
{effect_rows(effects, "buff", "💚 얻는 것")}
{effect_rows(effects, "debuff", "💔 치르는 대가")}
<div class="fx-note">※ 실제 영양 성분을 바탕으로 AI가 어림잡은 재미용 수치예요. 실제 제품과 다를 수 있어요.</div>
<div class="effect">✨ {e(item["stats"]["special"])}</div>
<div class="lore">📜 {e(item['lore'])}</div>
<div class="merchant-label">🧙 떠돌이 상인의 한마디</div>
""",
        )
        if pitch is None:
            # stream: 토큰이 생성되는 대로 화면에 출력
            pitch = st.write_stream(merchant_chain.stream(item))
        else:
            st.markdown(pitch)
    return pitch


# ── 사이드바: 인벤토리 ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎒 인벤토리")
    if not st.session_state.history:
        st.caption("아직 감정한 아이템이 없습니다.")
    for item, _ in st.session_state.history:
        r = rarity_of(item)
        st.markdown(
            f'<div class="inv"><span>{html.escape(item["food"])}</span>'
            f'<span style="color:{r["color"]}">● {r["key"].title()}</span></div>',
            unsafe_allow_html=True,
        )
    if st.session_state.history and st.button("🗑️ 인벤토리 비우기", use_container_width=True):
        st.session_state.history = []
        st.rerun()

# 지난 감정 결과 다시 그리기 (최근 것이 아래)
for i, (item, pitch) in enumerate(st.session_state.history):
    show_card(i, item, pitch)

user_input = st.chat_input("감정할 음식을 올려놓으세요 (쉼표로 여러 개: 바나나우유, 컵라면)")
if user_input:
    foods = [f.strip() for f in user_input.split(",") if f.strip()]
    with st.spinner("🔮 수정구슬이 빛나고 있습니다..."):
        if len(foods) == 1:
            items = [full_chain.invoke({"food": foods[0]})]  # invoke: 하나 실행
        else:
            items = full_chain.batch([{"food": f} for f in foods])  # batch: 병렬 실행

    start = len(st.session_state.history)
    for i, item in enumerate(items):
        pitch = show_card(start + i, item)
        st.session_state.history.append((item, pitch))

    best = {rarity_of(it)["key"] for it in items}
    st.session_state.celebrate = (
        "mythic" if "mythic" in best else "legendary" if "legendary" in best else None
    )
    st.rerun()  # 사이드바 인벤토리 갱신

# 높은 등급이 나오면 축하 효과 (rerun 뒤에 실행해야 화면에 남습니다)
celebrate = st.session_state.pop("celebrate", None)
if celebrate == "mythic":
    st.balloons()
    st.toast("🌈 신화 등급 등장!! 전설이 현실이 되었습니다!", icon="🌈")
elif celebrate == "legendary":
    st.snow()
    st.toast("🟣 전설 등급 획득!", icon="✨")
