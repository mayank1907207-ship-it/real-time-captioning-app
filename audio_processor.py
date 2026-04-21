"""
============================================================
  engine/audio_processor.py — Audio Processing Module
  Handles microphone configuration, noise calibration,
  and audio quality settings for better recognition.
============================================================
"""

import speech_recognition as sr


def configure_recognizer(recognizer):
    """
    Apply optimal settings to the recognizer instance.
    - energy_threshold: minimum audio level to detect as speech
    - dynamic_energy_threshold: auto-adjusts to environment
    - pause_threshold: seconds of silence = end of phrase
    - phrase_threshold: minimum phrase length to process
    """
    recognizer.energy_threshold          = 300
    recognizer.dynamic_energy_threshold  = True
    recognizer.dynamic_energy_adjustment_damping = 0.15
    recognizer.pause_threshold           = 0.8
    recognizer.phrase_threshold          = 0.3
    recognizer.non_speaking_duration     = 0.5

    print(f"  [AUDIO] Recognizer configured.")
    print(f"  [AUDIO] Energy threshold : {recognizer.energy_threshold}")
    print(f"  [AUDIO] Dynamic threshold: {recognizer.dynamic_energy_threshold}")


def calibrate_noise(recognizer, source, duration=1.5):
    """
    Calibrate microphone against ambient background noise.
    Should be called once at the start of each session.
    duration: seconds to sample background noise.
    """
    print(f"  [AUDIO] Calibrating for ambient noise ({duration}s)...")
    try:
        recognizer.adjust_for_ambient_noise(source, duration=duration)
        print(f"  [AUDIO] Calibration done. New threshold: {recognizer.energy_threshold:.0f}")
    except Exception as e:
        print(f"  [AUDIO] Calibration warning: {e} — using default threshold.")


def get_audio_quality_label(energy_level):
    """
    Returns a human-readable label for current audio quality
    based on energy level reading.
    Used for diagnostic display in logs.
    """
    if energy_level < 100:
        return "VERY LOW — check microphone"
    elif energy_level < 300:
        return "LOW — speak louder"
    elif energy_level < 600:
        return "GOOD"
    elif energy_level < 1000:
        return "HIGH — possible noise"
    else:
        return "VERY HIGH — too noisy"


def is_microphone_available():
    """
    Quick check to see if any microphone is available on system.
    Returns True/False — used for pre-flight check.
    """
    try:
        mics = sr.Microphone.list_microphone_names()
        return len(mics) > 0
    except Exception:
        return False