"""
============================================================
  CAPTIONAI — REALTIME CAPTIONING SYSTEM
  Main Entry Point
  Run this file to start the server: python app.py
============================================================
"""

from server import create_app

if __name__ == '__main__':
    print("\n╔══════════════════════════════════════════╗")
    print("║       CAPTIONAI — v2.0                   ║")
    print("║       Diploma Major Project              ║")
    print("║       Realtime Captioning System         ║")
    print("╚══════════════════════════════════════════╝")
    print("\n  Required packages:")
    print("    pip install flask speechrecognition pyaudio")
    print("\n  If pyaudio fails on Python 3.13:")
    print("    pip install pyaudio --only-binary=:all:")
    print("\n  Open browser at:")
    print("    http://127.0.0.1:5000\n")

    app = create_app()
    app.run(debug=True, use_reloader=False, host='0.0.0.0', port=5000)