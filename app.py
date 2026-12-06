"""Entry point for running Sportify AI locally or via WSGI (gunicorn app:app)."""

from __future__ import annotations

import os
import sys
import threading

from backend import create_app

app = create_app()


if __name__ == "__main__":
    if "streamlit" in sys.modules:
        import streamlit as st

        st.set_page_config(page_title="Sportify AI", layout="centered")
        st.error(
            "Sportify AI is a Python Flask + HTML/CSS/JS web application and cannot serve Flask API routes on Streamlit Community Cloud."
        )
        st.info(
            "Deploy this repository on a Flask/WSGI host such as Render or Railway with `gunicorn app:app --bind 0.0.0.0:$PORT`, or run locally with `python app.py`."
        )
    else:
        is_dev = app.config.get("FLASK_ENV") == "development"
        in_main_thread = threading.current_thread() is threading.main_thread()
        app.run(
            host=os.environ.get("HOST", "127.0.0.1"),
            port=app.config.get("PORT", 5000),
            debug=is_dev,
            use_reloader=is_dev and in_main_thread,
        )
