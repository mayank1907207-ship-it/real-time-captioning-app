"""
============================================================
  server.py — Flask Application Factory
  Creates and configures the Flask app
  Registers all route blueprints
============================================================
"""

from flask import Flask, render_template
from routes.speech_routes import speech_bp
from routes.transcript_routes import transcript_bp
from routes.system_routes import system_bp


def create_app():
    """
    Application Factory Pattern:
    Creates Flask app, registers all blueprints (route modules).
    """
    app = Flask(__name__)

    # ── Register Blueprints (route groups) ──
    app.register_blueprint(speech_bp)       # /api/start, /api/stop
    app.register_blueprint(transcript_bp)   # /api/transcript, /api/clear, /api/save
    app.register_blueprint(system_bp)       # /api/stats, /api/mics

    # ── Main page route ──
    @app.route('/')
    def index():
        return render_template('index.html')

    return app