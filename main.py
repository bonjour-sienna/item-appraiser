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
from typing import Literal

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough
from langchain_anthropic import ChatAnthropic
from pydantic import BaseModel, Field

load_dotenv()
if not os.getenv("ANTHROPIC_API_KEY"):
    print(".env 파일에 ANTHROPIC_API_KEY=... 를 넣고 다시 실행하세요.")
    raise SystemExit

model = ChatAnthropic(model="claude-haiku-5-5")
# 이름은 카드의 얼굴이라 드립 감각이 좋은 Sonnet에게 맡깁니다. (나머지는 빠르고 싼 Haiku)
# 기본값(high)은 이름 하나에 30초 가까이 걸려서 medium으로 낮춥니다. (low는 빠르지만 이름이 비슷해짐)
name_model = ChatAnthropic(model="claude-sonnet-5-5", effort="medium")
parser = StrOutputParser()

# ── 1) 가장 기본 체인: prompt | model | parser ─────────────────────────
def clean_name(name: str) -> str:
    """모델이 이름을 **굵게** 하거나 따옴표로 통째로 감싸 보낸 경우 벗겨 냅니다."""
    name = name.strip().strip("*").strip()
    quotes = {"'": "'", "‘": "’", '"': '"', "“": "”"}
    if len(name) > 1 and quotes.get(name[0]) == name[-1]:
        name = name[1:-1].strip()
    return name


class NameIdeas(BaseModel):
    candidates: list[str] = Field(description="서로 다른 웃음 기법으로 지은 이름 후보 5개")
    best: str = Field(description="후보 중 가장 웃긴 이름 하나를 그대로 옮겨 적기")


name_chain = (
    ChatPromptTemplate.from_template(
        "편의점 음식 '{food}'을(를) RPG 아이템으로 감정할 거야. 듣자마자 피식 웃음이 나는 아이템 이름을 지어 줘.\n"
        "웃음의 핵심은 낙차야: 장엄한 판타지 말투에 짠하고 현실적인 내용을 담아.\n"
        "후보 5개는 각각 다른 기법을 하나씩 써:\n"
        "1. 게임 아이템 문법 패러디: +강화 수치, [저주받은], [귀속], (세트 효과), 내구도 같은 표기\n"
        "2. 말장난: 이 음식 이름이나 특징으로 만드는 동음이의어·발음 비틀기\n"
        "3. 실제 부작용: 먹고 나서 실제로 생기는 일(다음 날 붓기, 혈당, 입 냄새, 화장실 등)\n"
        "4. 공감 상황: 이 음식을 먹게 되는 짠한 순간(야근, 시험 기간, 월급날 전, 자취방, 다이어트 결심 직후)\n"
        "5. 자유: 위 기법을 섞거나 더 웃긴 아이디어\n"
        "규칙:\n"
        "- 이 음식에만 들어맞아야 해. 다른 음식에 붙여도 말이 되면 실패야.\n"
        "- 25자 이내. 설명하려 들지 말고 한 방에 꽂히게.\n"
        "- '야근', '용사', '전설', '새벽'은 쓰지 마. 너무 흔해서 안 웃겨.\n"
        "best를 고르는 기준: 이 음식을 먹어 본 사람이 'ㅋㅋ 맞아' 할 것, 마지막에 반전이 꽂힐 것, 짧을 것. "
        "길고 설명적인 후보는 탈락.\n"
        "- 아래 예시는 웃음의 결만 보여 주는 거야. 단어나 꼴을 그대로 가져다 쓰지 마.\n"
        "  예시: '[저주받은] 옆구리가 터진 자의 마지막 한 줄 +3'(김밥), "
        "'어제의 나를 용서하는 해독의 성배'(숙취해소제), "
        "'씹을수록 턱만 강해지는 곰 일족의 유해'(곰젤리), "
        "'반쯤 녹아 내린 빙결 왕관 (내구도 12%)'(아이스크림)"
    )
    # Sonnet 5.5는 도구 호출을 강제하는 방식을 받지 않아서 json_schema 방식으로 받습니다.
    | name_model.with_structured_output(NameIdeas, method="json_schema")
    | RunnableLambda(lambda ideas: clean_name(ideas.best))
)

lore_chain = (
    ChatPromptTemplate.from_template(
        "편의점 음식 '{food}'에 얽힌 장엄하고 웃긴 전설을 2문장으로 써 줘. "
        "이 음식만의 특징(맛, 생김새, 포장, 먹는 상황)을 넣고, "
        "'태초에'나 '편의점 냉장고 깊은 곳'으로 시작하지 마."
    )
    | model
    | parser
)


# ── 능력치: 먹으면 실제로 얻는 효과(버프)와 치르는 대가(디버프) ───────────
# 글 대신 정해진 모양(JSON)으로 받으려고 model.with_structured_output(스키마)를 씁니다.
class Effect(BaseModel):
    """먹으면 실제로 몸에 생기는 효과 하나"""

    emoji: str = Field(description="효과를 나타내는 이모지 하나")
    name: str = Field(description="효과 이름, 10자 이내. 예: 당 충전, 혈당 스파이크, 다음 날 얼굴 붓기")
    kind: Literal["buff", "debuff"] = Field(description="buff: 얻는 좋은 효과, debuff: 치르는 대가")
    power: int = Field(description="효과 세기, 1~100")
    reason: str = Field(description="실제 근거 한 줄. 예: 당류 약 27g, 하루 권장량의 절반")


class Stats(BaseModel):
    effects: list[Effect] = Field(description="buff 2~3개와 debuff 2~3개")
    special: str = Field(description="이 효과들을 게임 스킬처럼 재치 있게 표현한 특수효과. 한 문장, 50자 이내")


def tidy_stats(stats: Stats) -> dict:
    """세기를 1~100 안으로 맞추고, 화면과 다음 체인이 쓰기 쉬운 dict로 바꿉니다."""
    data = stats.model_dump()
    for fx in data["effects"]:
        fx["power"] = max(1, min(100, fx["power"]))
    data["effects"] = data["effects"][:6]
    return data


stat_chain = (
    ChatPromptTemplate.from_template(
        "편의점 음식 '{food}'을(를) 먹으면 실제로 몸과 기분에 생기는 효과를 RPG 버프·디버프로 감정해 줘.\n"
        "- 공격력·방어력 같은 판타지 능력치는 쓰지 마. 이 음식의 실제 영양 성분과 특징"
        "(당류, 나트륨, 지방, 카페인, 단백질, 칼로리, 포만감, 맛이 주는 기분)을 근거로 해.\n"
        "- 이 음식에서 특히 두드러지는 것을 골라. 단 음식이면 혈당 스파이크·당뇨 위험, "
        "짠 음식이면 나트륨 과다·다음 날 붓기처럼.\n"
        "- power는 정직하게 매겨. 이 음식 1개가 그 성분 하루 권장량에서 차지하는 비율이나 체감 정도에 맞춰, "
        "약하면 10~30, 두드러지면 60~90. 100은 정말 극단적인 경우만.\n"
        "- reason에는 실제 수치를 '약'을 붙여 짧게 적어."
    )
    | model.with_structured_output(Stats)
    | RunnableLambda(tidy_stats)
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
# 효과가 셀수록(좋든 나쁘든) 극단적인 음식이니 높은 등급을 줍니다.
def decide_rarity(data: dict) -> str:
    powers = sorted((fx["power"] for fx in data["stats"]["effects"]), reverse=True)
    score = sum(powers[:3])  # 가장 센 효과 3개의 합 (최대 300)
    if score >= 225:
        return "🌈 신화(Mythic)"
    if score >= 200:
        return "🟣 전설(Legendary)"
    if score >= 165:
        return "🔵 희귀(Rare)"
    return "⚪ 일반(Common)"


# ── 4) 상인의 한마디: 앞 단계 결과를 받아 다시 LLM 호출 ────────────────
def merchant_inputs(item: dict) -> dict:
    def listing(kind: str) -> str:
        return ", ".join(fx["name"] for fx in item["stats"]["effects"] if fx["kind"] == kind)

    return {
        "name": item["name"],
        "rarity": item["rarity"],
        "buffs": listing("buff"),
        "debuffs": listing("debuff"),
    }


merchant_chain = (
    RunnableLambda(merchant_inputs)
    | ChatPromptTemplate.from_template(
        "너는 수상한 떠돌이 상인이야. 아이템 '{name}'(등급: {rarity})을 "
        "손님에게 과장되게 팔려는 대사를 한 문장으로 해 줘. "
        "좋은 효과({buffs})는 한껏 부풀리고, 대가({debuffs})는 슬쩍 얼버무려. "
        "'허허, 손님'으로 시작하지 마."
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
    for fx in item["stats"]["effects"]:
        sign = "+" if fx["kind"] == "buff" else "-"
        print(f"   {sign} {fx['emoji']} {fx['name']} {fx['power']:>3}  ({fx['reason']})")
    print(f"✨ 특수효과: {item['stats']['special']}")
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
