import os, sys
from flask import Flask

# --- FIX: allow absolute imports even when running as module ---
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from api.compare_api import bp as compare_bp


def create_app():
    app = Flask(__name__)
    app.register_blueprint(compare_bp)
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
