"""
============================================================
  routes/system_routes.py — System Information Routes
  Handles: /api/stats  → Live session statistics
           /api/mics   → List available microphones
           /api/health → Server health check
============================================================
"""

from flask import Blueprint, jsonify
import speech_recognition as sr
import state

system_bp = Blueprint('system', __name__)


@system_bp.route('/api/stats', methods=['GET'])
def get_stats():
    """
    GET /api/stats
    Returns real-time session statistics:
    listening status, line count, word count, duration.
    """
    return jsonify(state.get_stats_dict())


@system_bp.route('/api/mics', methods=['GET'])
def list_microphones():
    """
    GET /api/mics
    Detects and lists all available microphone devices.
    Used by frontend to display current mic info.
    """
    try:
        mic_names = sr.Microphone.list_microphone_names()
        return jsonify({
            "mics":    mic_names,
            "count":   len(mic_names),
            "default": mic_names[0] if mic_names else None
        })
    except Exception as e:
        return jsonify({
            "mics":  [],
            "count": 0,
            "error": str(e)
        })


@system_bp.route('/api/health', methods=['GET'])
def health_check():
    """
    GET /api/health
    Simple ping endpoint to verify server is running.
    Frontend uses this to show connection status.
    """
    return jsonify({
        "status":  "ok",
        "server":  "CaptionAI v2.0",
        "backend": "Flask + SpeechRecognition"
    })