# run_ids.py
# Run the whole IDS pipeline:
# 1) Start flow-based sniffer (sniffer_flow_ids.py) -> writes flows_for_model.csv
# 2) Start Streamlit dashboard (app.py)
# 3) When dashboard is closed, stop the sniffer.

import subprocess
import sys
import os
import time

def main():
    # Use the same Python interpreter that runs this script
    PYTHON = sys.executable

    # Resolve paths relative to this file
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sniffer_script = os.path.join(base_dir, "packet_sniffer", "sniffer_01.py")
    app_script = os.path.join(base_dir, "app.py")

    if not os.path.exists(sniffer_script):
        print(f"[!] sniffer_flow_ids.py not found at: {sniffer_script}")
        return

    if not os.path.exists(app_script):
        print(f"[!] app.py (Streamlit dashboard) not found at: {app_script}")
        return

    print("[*] Starting flow-based sniffer...")
    sniffer_proc = subprocess.Popen([PYTHON, sniffer_script], cwd=base_dir)

    # Give sniffer a moment to start writing flows_for_model.csv
    time.sleep(2)

    print("[*] Launching Streamlit dashboard...")
    try:
        # This will open the dashboard in a browser
        subprocess.call(["streamlit", "run", app_script], cwd=base_dir)
    finally:
        print("[*] Stopping sniffer...")
        # Ask sniffer process to terminate
        sniffer_proc.terminate()
        try:
            sniffer_proc.wait(timeout=5)
        except Exception:
            pass
        print("[+] IDS stopped. Goodbye.")

if __name__ == "__main__":
    main()
