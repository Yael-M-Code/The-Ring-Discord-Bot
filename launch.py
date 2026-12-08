# made with AI

import subprocess
import sys
import time

# Starts the bot script and keeps it running while this launcher stays open
process = subprocess.Popen([sys.executable, "main.py"])

try:
    # Auto-restarts bot.py if it crashes, until you press Ctrl+C to stop the launcher
    while True:
        return_code = process.wait()
        print(f"Bot: 🟠 I exited with code {return_code}. Restarting in 5 seconds...")
        time.sleep(5)
        process = subprocess.Popen([sys.executable, "main.py"])
except KeyboardInterrupt:
    print("   Bot: 🔴 You wanna stop? Baiiii...")
    process.terminate()
    process.wait()