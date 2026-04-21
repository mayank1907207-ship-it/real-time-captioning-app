"""
============================================================
  routes/speech_routes.py — Speech Control Routes
  Handles: /api/start  → Start microphone and recognition
           /api/stop   → Stop microphone and recognition
============================================================
"""

from flask import Blueprint, jsonify
from datetime import datetime
import threading
import state
from engine.recognizer import run_recognition_loop

speech_bp = Blueprint('speech', __name__)


@speech_bp.route('/api/start', methods=['POST'])
def start_listening():
    """
    POST /api/start
    Starts the background speech recognition thread.
    Returns session start time and status.
    """
    if state.is_listening:
        return jsonify({
            "status":  "already_running",
            "message": "Recognition already active"
        })

    # Set global flags
    state.is_listening  = True
    state.session_start = datetime.now()

    # Launch mic loop in background daemon thread
    state.listen_thread = threading.Thread(
        target=run_recognition_loop,
        daemon=True
    )
    state.listen_thread.start()

    return jsonify({
        "status":  "started",
        "time":    state.session_start.strftime('%H:%M:%S'),
        "message": "Microphone active — capturing speech"
    })


@speech_bp.route('/api/stop', methods=['POST'])
def stop_listening():
    """
    POST /api/stop
    Signals the recognition loop to stop.
    Returns session summary.
    """
    state.is_listening = False

    duration = ""
    if state.session_start:
        secs     = int((datetime.now() - state.session_start).total_seconds())
        duration = f"{secs // 60}m {secs % 60}s"

    return jsonify({
        "status":   "stopped",
        "duration": duration,
        "lines":    len(state.transcript_data),
        "words":    state.word_count
    })