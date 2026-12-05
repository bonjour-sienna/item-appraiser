"""🗡️ 편의점 전설의 아이템 감정소 — LCEL 샘플

평범한 편의점 음식을 넣으면, 판타지 RPG의 '전설 아이템'으로 감정해 줍니다.

LCEL(LangChain Expression Language) 핵심 문법을 한 파일에서 모두 써 봅니다.
  1) prompt | model | parser      : 파이프(|)로 체인 연결
  2) RunnableParallel             : 여러 체인을 동시에 실행
  3) RunnablePassthrough.assign   : 입력은 유지하고 새 키를 덧붙이기
  4) RunnableLambda               : 일반 파이썬 함수를 체인 부품으로
  5) .invoke / .batch / .stream   : 하나 감정 / 여러 개 감정 / 상인 대사 실시간 출력
"""
import os
from operator import itemgetter

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough
from langchain_anthropic import ChatAnthropic

load_dotenv()
if not os.getenv("ANTHROPIC_API_KEY"):
    print(".env 파일에 ANTHROPIC_API_KEY=... 를 넣고 다시 실행하세요.")
    raise SystemExit

model = ChatAnthropic(model="claude-haiku-5-5")
parser = StrOutputParser()

# ── 1) 가장 기본 체인: prompt | model | parser ─────────────────────────
name_chain = (
    ChatPromptTemplate.from_template(
        "편의점 음식 '{food}'을(를) 판타지 RPG 전설 아이템으로 바꾼 이름을 하나만 지어 줘.\n"
        "- 그 음식만의 특징(맛, 생김새, 포장, 먹는 방법, 먹는 상황)에서 이름을 끌어와. "
        "다른 음식에 붙여도 말이 되는 이름은 실패야.\n"
        "- 아래 예시는 말투만 보여 주는 것이야. 예시의 단어(불멸, 새벽, 세 시 등)나 'A의 B of C' 꼴을 그대로 따라 하지 마.\n"
        "  예시: '얼어붙은 왕관 — 끝없이 녹는 자의 유산'(아이스크림), "
        "'뚜껑 아래 잠든 세 번째 달걀'(컵라면), '젓가락 결투자의 마지막 한 줄'(김밥)\n"
        "이름만 출력해."
    )
    | model
    | parser
    # 모델이 이름을 **굵게**나 따옴표로 감싸 보내는 경우가 있어 벗겨 냅니다.
    | RunnableLambda(lambda text: text.strip().strip("*'‘’\"“” ").strip())
)

lore_chain = (
    ChatPromptTemplate.from_template(
        "편의점 음식 '{food}'에 얽힌 장엄하고 웃긴 전설을 2문장으로 써 줘."
    )
    | model
    | parser
)

stat_chain = (
    ChatPromptTemplate.from_template(
        "편의점 음식 '{food}'의 RPG 능력치를 정해 줘. "
        "형식: 공격력 N / 방어력 N / 특수효과: ... (한 줄, N은 1~999)"
    )
    | model
    | parser
)

# ── 2) RunnableParallel: 이름·전설·능력치를 동시에 생성 ─────────────────
# dict를 체인에 넣으면 자동으로 RunnableParallel이 됩니다.
appraise = RunnableParallel(
    food=itemgetter("food"),  # 원래 입력도 다음 단계로 넘겨 줍니다.
    name=name_chain,
    lore=lore_chain,
    stats=stat_chain,
)

# ── 3) RunnableLambda: 파이썬 함수로 등급 판정 (LLM 호출 없음) ──────────
def decide_rarity(data: dict) -> str:
    score = sum(ord(c) for c in data["food"]) % 100
    if score >= 90:
        return "🌈 신화(Mythic)"
    if score >= 60:
        return "🟣 전설(Legendary)"
    if score >= 30:
        return "🔵 희귀(Rare)"
    return "⚪ 일반(Common)"


# ── 4) 상인의 한마디: 앞 단계 결과를 받아 다시 LLM 호출 ────────────────
merchant_chain = (
    ChatPromptTemplate.from_template(
        "너는 수상한 떠돌이 상인이야. 아이템 '{name}'(등급: {rarity})을 "
        "손님에게 과장되게 팔려는 대사를 한 문장으로 해 줘."
    )
    | model
    | parser
)

# ── 5) 전체 파이프라인: RunnablePassthrough.assign으로 키를 차곡차곡 쌓기 ─
# {"food"} → {"food", name, lore, stats} → +rarity
# 상인 대사(merchant_chain)는 실시간으로 보여 주려고 따로 .stream()으로 실행합니다.
full_chain = appraise | RunnablePassthrough.assign(rarity=RunnableLambda(decide_rarity))


def print_card(item: dict) -> None:
    print("━" * 50)
    print(f"🍙 원재료  : {item['food']}")
    print(f"⚔️  아이템  : {item['name']}")
    print(f"✨ 등급    : {item['rarity']}")
    print(f"📊 능력치  : {item['stats']}")
    print(f"📜 전설    : {item['lore']}")

    # stream: 상인 대사를 토큰이 생성되는 대로 실시간 출력
    print("🧙 상인    : ", end="", flush=True)
    for chunk in merchant_chain.stream(item):
        print(chunk, end="", flush=True)
    print()


if __name__ == "__main__":
    print("🗡️  편의점 전설의 아이템 감정소에 오신 걸 환영합니다!")
    print("   감정할 음식을 입력하세요. 쉼표로 여러 개 입력하면 한꺼번에 감정합니다.")
    print("   (종료: 엔터만 누르거나 q 입력)\n")

    while True:
        try:
            user_input = input("🍙 감정할 음식 > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if user_input in ("", "q", "quit", "exit"):
            break

        foods = [f.strip() for f in user_input.split(",") if f.strip()]
        print("🔮 감정 중...")

        if len(foods) == 1:
            # invoke: 하나 실행
            print_card(full_chain.invoke({"food": foods[0]}))
        else:
            # batch: 여러 개를 한 번에 (내부적으로 병렬 처리)
            for card in full_chain.batch([{"food": f} for f in foods]):
                print_card(card)
        print()

    print("👋 감정소 문을 닫습니다. 또 오세요!")
