"""
============================================================
  engine/recognizer.py — Core Speech Recognition Engine
  Handles microphone input, audio capture,
  Google Speech API calls, and result processing.
============================================================
"""

import re
import speech_recognition as sr
import threading
import state
from engine.audio_processor import configure_recognizer, calibrate_noise


# ── Shared recognizer instance ──
recognizer = sr.Recognizer()


def run_recognition_loop():
    """
    Main recognition loop — runs in a background thread.
    Continuously captures audio and sends for recognition
    as long as state.is_listening is True.
    """
    configure_recognizer(recognizer)

    mic = _get_microphone()
    if mic is None:
        return  # Error already logged to state

    with mic as source:
        calibrate_noise(recognizer, source)
        print("  [ENGINE] Listening started...\n")

        while state.is_listening:
            audio = _capture_audio(source)
            if audio is not None:
                # Recognize in parallel thread — never miss audio
                threading.Thread(
                    target=_process_audio,
                    args=(audio,),
                    daemon=True
                ).start()

    print("  [ENGINE] Listening stopped.\n")


def _get_microphone():
    """
    Detect and return the default system microphone.
    Logs error to state if microphone not found.
    """
    try:
        names = sr.Microphone.list_microphone_names()
        print(f"\n  [ENGINE] Found {len(names)} microphone(s):")
        for i, n in enumerate(names):
            print(f"    [{i}] {n}")
        return sr.Microphone()
    except Exception as e:
        err = f"Microphone not found: {str(e)}"
        print(f"  [ENGINE] ERROR: {err}")
        state.add_entry(err, "error")
        state.is_listening = False
        return None


def _capture_audio(source):
    """
    Listen for a single phrase from the audio source.
    Returns audio object or None on timeout/error.
    """
    try:
        return recognizer.listen(source, timeout=6, phrase_time_limit=15)
    except sr.WaitTimeoutError:
        return None
    except Exception as e:
        if state.is_listening:
            state.add_entry(f"Capture error: {str(e)}", "error")
        return None


def _process_audio(audio):
    """
    Send captured audio to Google Speech Recognition API.
    Cleans result text and saves it to state.
    """
    try:
        raw_text = recognizer.recognize_google(audio, language='en-IN')
        if raw_text.strip():
            clean = _clean_text(raw_text)
            state.add_entry(clean, "caption")
            print(f"  [ENGINE] Captured: {clean}")

    except sr.UnknownValueError:
        pass  # Unclear audio — skip silently
    except sr.RequestError as e:
        state.add_entry(f"Google API error: {str(e)}", "error")
    except Exception as e:
        state.add_entry(f"Recognition error: {str(e)}", "error")


def _clean_text(text):
    """
    Clean recognized text:
    - Strip extra spaces
    - Capitalize first letter
    - Add period if no ending punctuation
    - Remove filler words (um, uh, hmm)
    """
    # Strip whitespace
    text = ' '.join(text.split())

    # Remove filler words
    fillers = r'\b(um|uh|hmm|ah|er)\b'
    text = re.sub(fillers, '', text, flags=re.IGNORECASE)
    text = ' '.join(text.split())

    # Capitalize first letter
    if text:
        text = text[0].upper() + text[1:]

    # Add period if no ending punctuation
    if text and text[-1] not in '.!?':
        text += '.'

    return text