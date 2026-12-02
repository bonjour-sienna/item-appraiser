"""Vercel 배포용 진입 파일.

Vercel은 `app`이라는 이름의 ASGI 앱을 찾습니다.
Streamlit 화면(app.py)을 ASGI 앱으로 감싸서 내보냅니다.

로컬에서 같은 방식으로 실행: .venv/bin/uvicorn server:app --port 8602
"""
import os
from pathlib import Path

# Vercel은 /tmp 말고는 파일을 쓸 수 없습니다. Streamlit이 홈 폴더(~/.streamlit)에
# 파일을 쓰려다 멈추지 않도록, streamlit을 불러오기 전에 홈 폴더를 /tmp로 바꿉니다.
if os.getenv("VERCEL"):
    os.environ["HOME"] = "/tmp"

from streamlit.starlette import App  # noqa: E402

app = App(Path(__file__).parent / "app.py")
