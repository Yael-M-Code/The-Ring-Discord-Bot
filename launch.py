import signal
import subprocess
import sys
import time

scripts = {
    "command": subprocess.Popen([sys.executable, "-u", "command.py"]),
    "event": subprocess.Popen([sys.executable, "-u", "event.py"]),
}

try:
    while True:
        for name, proc in list(scripts.items()):
            code = proc.poll()
            if code == 0:
                print(f"Bot: 🔵 {name}.py finished cleanly (code 0). Not restarting.")
                scripts.pop(name)
            elif code is not None:
                print(f"Bot: 🟠 I exited ({name}.py) with code {code}. Restarting in 5 seconds...")
                time.sleep(5)
                scripts[name] = subprocess.Popen([sys.executable, "-u", f"{name}.py"])
        time.sleep(2)
except KeyboardInterrupt:
    print("   Bot: 🔴 You wanna stop? Baiiii...")
    for proc in scripts.values():
        proc.send_signal(signal.SIGINT)
    for proc in scripts.values():
        proc.wait()
