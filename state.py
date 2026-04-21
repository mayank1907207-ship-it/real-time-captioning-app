"""
============================================================
  state.py — Shared Application State
  Central store for all runtime data
  Imported by all modules that need shared state
============================================================
"""

from datetime import datetime

# ── Transcript Storage ──
transcript_data = []        # List of all captured caption lines
word_count      = 0         # Total words captured in session

# ── Listening Control ──
is_listening  = False       # Flag to start/stop mic loop
listen_thread = None        # Background thread reference

# ── Session Tracking ──
session_start = None        # datetime when session started


def reset_state():
    """Reset all state to initial values (used on Clear)."""
    global transcript_data, word_count, session_start
    transcript_data = []
    word_count      = 0
    session_start   = None


def add_entry(text, entry_type="caption"):
    """
    Add a new line to the transcript store.
    entry_type: 'caption' | 'error'
    """
    global word_count
    words = len(text.strip().split()) if entry_type == "caption" else 0
    word_count += words

    transcript_data.append({
        "time":  datetime.now().strftime('%H:%M:%S'),
        "text":  text.strip(),
        "words": words,
        "type":  entry_type
    })


def get_session_duration():
    """Return formatted session duration string MM:SS."""
    if not session_start:
        return "00:00"
    secs = int((datetime.now() - session_start).total_seconds())
    return f"{secs // 60:02d}:{secs % 60:02d}"


def get_stats_dict():
    """Return a dictionary of current session statistics."""
    return {
        "listening": is_listening,
        "lines":     len(transcript_data),
        "words":     word_count,
        "duration":  get_session_duration()
    }