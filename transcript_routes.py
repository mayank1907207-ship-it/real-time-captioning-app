"""
============================================================
  routes/transcript_routes.py — Transcript Management Routes
  Handles: /api/transcript  → Fetch new caption lines
           /api/clear       → Clear all transcript data
           /api/save        → Save transcript to .txt file
============================================================
"""

from flask import Blueprint, jsonify, request
import os
from datetime import datetime
import state

transcript_bp = Blueprint('transcript', __name__)


@transcript_bp.route('/api/transcript', methods=['GET'])
def get_transcript():
    """
    GET /api/transcript?since=N
    Returns only new lines since index N (for polling).
    Also returns total count, word count, listening status.
    """
    since     = request.args.get('since', 0, type=int)
    new_lines = state.transcript_data[since:]

    return jsonify({
        "lines":     new_lines,
        "total":     len(state.transcript_data),
        "words":     state.word_count,
        "listening": state.is_listening
    })


@transcript_bp.route('/api/clear', methods=['POST'])
def clear_transcript():
    """
    POST /api/clear
    Clears all stored transcript lines and resets counters.
    """
    state.reset_state()
    return jsonify({
        "status":  "cleared",
        "message": "All transcript data removed"
    })


@transcript_bp.route('/api/save', methods=['POST'])
def save_transcript():
    """
    POST /api/save
    Saves full transcript to a timestamped .txt file
    inside the saved_transcripts/ folder.
    """
    if not state.transcript_data:
        return jsonify({
            "status":  "empty",
            "message": "No transcript to save yet."
        })

    # Create output folder if not exists
    os.makedirs("saved_transcripts", exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename  = f"saved_transcripts/transcript_{timestamp}.txt"

    _write_transcript_file(filename)

    return jsonify({
        "status":   "saved",
        "filename": filename,
        "lines":    len(state.transcript_data),
        "words":    state.word_count
    })


def _write_transcript_file(filename):
    """
    Internal helper: Formats and writes transcript to disk.
    Separated from route logic for clean code structure.
    """
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("╔══════════════════════════════════════════╗\n")
        f.write("║       CAPTIONAI — LECTURE TRANSCRIPT     ║\n")
        f.write("║       Realtime Captioning System v2.0    ║\n")
        f.write("╚══════════════════════════════════════════╝\n\n")
        f.write(f"  Date       : {datetime.now().strftime('%d %B %Y')}\n")
        f.write(f"  Time       : {datetime.now().strftime('%I:%M %p')}\n")
        f.write(f"  Total Lines: {len(state.transcript_data)}\n")
        f.write(f"  Total Words: {state.word_count}\n")
        f.write(f"  Duration   : {state.get_session_duration()}\n")
        f.write("\n" + "─" * 46 + "\n\n")

        for i, line in enumerate(state.transcript_data, 1):
            prefix = "  [ERR]" if line['type'] == 'error' else f"  [{i:03d}]"
            f.write(f"{prefix} [{line['time']}]  {line['text']}\n")

        f.write("\n" + "─" * 46 + "\n")
        f.write("  END OF TRANSCRIPT — CaptionAI v2.0\n")