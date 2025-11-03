# src/app.py
from flask import Flask
from compare_api import bp as compare_bp

def create_app():
    app = Flask(__name__)
    app.register_blueprint(compare_bp)  # Register the Compare API
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
