# ⚔️ 편의점 전설의 아이템 감정소

평범한 편의점 음식을 넣으면 판타지 RPG 전설 아이템으로 감정해 주는 LangChain **LCEL** 샘플입니다.

## 쓰인 LCEL 문법

| 문법 | 하는 일 |
|---|---|
| `prompt \| model \| parser` | 아이템 이름·전설·능력치 체인 |
| `RunnableParallel` | 세 체인을 동시에 실행 |
| `RunnableLambda` | 파이썬 함수로 등급 판정 |
| `RunnablePassthrough.assign` | 결과에 등급 키 덧붙이기 |
| `.invoke` / `.batch` / `.stream` | 하나 / 여러 개 / 상인 대사 실시간 출력 |

## 로컬 실행

```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # ANTHROPIC_API_KEY 입력
.venv/bin/python main.py          # 터미널 버전
.venv/bin/streamlit run app.py    # 웹 버전
```

## Vercel 배포

`server.py`가 Streamlit 화면(app.py)을 ASGI 앱(`streamlit.starlette.App`)으로 감싸서 내보내고, Vercel이 이 `app`을 실행합니다.

```bash
npx vercel env add ANTHROPIC_API_KEY production   # 키 등록 (한 번만)
npx vercel deploy --prod
```
