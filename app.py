"""Entry point for running Sportify AI locally."""

from __future__ import annotations

import os

from backend import create_app

app = create_app()


if __name__ == "__main__":
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=app.config.get("PORT", 5000),
        debug=app.config.get("FLASK_ENV") == "development",
    )
