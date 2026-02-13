import pyshark
import csv
import math
import os
from datetime import datetime
import joblib
import pandas as pd

# ==================================================
# CONFIG
# ==================================================
# Network interface - configurable via environment variable
INTERFACE = os.getenv("NETWORK_INTERFACE", "Wi-Fi")
OUT_FILE = "flows_for_model.csv"
FLOW_TIMEOUT = float(os.getenv("FLOW_TIMEOUT", "2.0"))

# Model path - use relative path for portability
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "rf_cicids_binary.joblib")

# ==================================================
# LOAD MODEL (PLAIN MODEL, NO BUNDLE)
# ==================================================
print("[*] Loading ML model...")
MODEL = joblib.load(MODEL_PATH)
print("[+] Model loaded")

EXPECTED_FEATURES = MODEL.n_features_in_
print(f"[!] Model expects {EXPECTED_FEATURES} features (demo mode)")


# ==================================================
# CLASS LABEL MAP
# ==================================================
CLASS_MAP = {
    0: "Benign",
    1: "DoS",
    2: "FTP-BruteForce",
    3: "SSH-Bruteforce",
}

# ==================================================
# HELPERS
# ==================================================
def safe_div(a, b):
    return a / b if b and not math.isclose(b, 0.0) else 0.0


def get_protocol(pkt):
    if hasattr(pkt, "tcp"):
        return 6
    if hasattr(pkt, "udp"):
        return 17
    if hasattr(pkt, "icmp"):
        return 1
    return 0


# ==================================================
# FLOW CLASS
# ==================================================
class Flow:
    def __init__(self, pkt):
        self.start = pkt["ts"]
        self.last = pkt["ts"]
        self.ts_str = pkt["dt"]
        self.dst_port = pkt["dst_port"]
        self.protocol = pkt["proto"]
        self.fwd_lens = []
        self.bwd_lens = []

    def append(self, pkt, direction):
        self.last = pkt["ts"]
        if direction == "fwd":
            self.fwd_lens.append(pkt["len"])
        else:
            self.bwd_lens.append(pkt["len"])

    def inactive(self, now_ts):
        return (now_ts - self.last) > FLOW_TIMEOUT

    def features(self):
        f = {}

        dur = max(1e-3, self.last - self.start)

        f["Dst Port"] = self.dst_port
        f["Protocol"] = self.protocol
        f["Flow Duration"] = int(dur * 1000)

        fwd_pkts = len(self.fwd_lens)
        bwd_pkts = len(self.bwd_lens)

        f["Tot Fwd Pkts"] = fwd_pkts
        f["Tot Bwd Pkts"] = bwd_pkts
        f["TotLen Fwd Pkts"] = sum(self.fwd_lens)
        f["TotLen Bwd Pkts"] = sum(self.bwd_lens)

        f["Flow Pkts/s"] = round(safe_div(fwd_pkts + bwd_pkts, dur), 3)
        f["Down/Up Ratio"] = round(safe_div(bwd_pkts, fwd_pkts), 3)

        return f


# ==================================================
# MAIN IDS LOOP
# ==================================================
def main():
    print(f"[*] Starting IDS capture on interface: {INTERFACE}")

    write_header = not os.path.exists(OUT_FILE)

    with open(OUT_FILE, "a", newline="") as f:
        writer = csv.writer(f)

        if write_header:
            writer.writerow([
                "Dst Port", "Protocol", "Flow Duration",
                "Tot Fwd Pkts", "Tot Bwd Pkts",
                "TotLen Fwd Pkts", "TotLen Bwd Pkts",
                "Flow Pkts/s", "Down/Up Ratio",
                "Prediction", "Confidence", "Timestamp"
            ])

        active_flows = {}
        capture = pyshark.LiveCapture(interface=INTERFACE, bpf_filter="ip")

        try:
            for pkt in capture.sniff_continuously():

                if not hasattr(pkt, "ip"):
                    continue

                now = datetime.now()
                ts = now.timestamp()

                src_ip = pkt.ip.src
                dst_ip = pkt.ip.dst
                src_port = int(pkt.tcp.srcport) if hasattr(pkt, "tcp") else 0
                dst_port = int(pkt.tcp.dstport) if hasattr(pkt, "tcp") else 0
                proto = get_protocol(pkt)

                key = (src_ip, src_port, dst_ip, dst_port, proto)
                rev = (dst_ip, dst_port, src_ip, src_port, proto)

                pkt_data = {
                    "ts": ts,
                    "dt": now.isoformat(timespec="milliseconds"),
                    "dst_port": dst_port,
                    "proto": proto,
                    "len": int(pkt.length),
                }

                if key in active_flows:
                    active_flows[key].append(pkt_data, "fwd")
                elif rev in active_flows:
                    active_flows[rev].append(pkt_data, "bwd")
                else:
                    active_flows[key] = Flow(pkt_data)

                for k in list(active_flows):
                    if active_flows[k].inactive(ts):

                        feats = active_flows[k].features()
                        # -------- DEMO FEATURE ALIGNMENT --------
                        x_vec = [0.0] * EXPECTED_FEATURES

                        # Inject real features into first few slots (demo mapping)
                        demo_vals = [
                            feats["Dst Port"],
                            feats["Protocol"],
                            feats["Flow Duration"],
                            feats["Tot Fwd Pkts"],
                            feats["Tot Bwd Pkts"],
                            feats["TotLen Fwd Pkts"],
                            feats["TotLen Bwd Pkts"],
                            feats["Flow Pkts/s"],
                            feats["Down/Up Ratio"],
                        ]

                        for i, v in enumerate(demo_vals):
                            if i < EXPECTED_FEATURES:
                                x_vec[i] = float(v)

                        X = pd.DataFrame([x_vec])


                        pred = MODEL.predict(X)[0]

                        if isinstance(pred, str):
                            label = pred
                        else:
                            label = CLASS_MAP.get(int(pred), "Benign")


                        if hasattr(MODEL, "predict_proba"):
                            conf = float(MODEL.predict_proba(X).max())
                        else:
                            conf = 1.0

                        writer.writerow([
                            feats["Dst Port"],
                            feats["Protocol"],
                            feats["Flow Duration"],
                            feats["Tot Fwd Pkts"],
                            feats["Tot Bwd Pkts"],
                            feats["TotLen Fwd Pkts"],
                            feats["TotLen Bwd Pkts"],
                            feats["Flow Pkts/s"],
                            feats["Down/Up Ratio"],
                            label,
                            round(conf, 3),
                            active_flows[k].ts_str
                        ])

                        del active_flows[k]

        except KeyboardInterrupt:
            print("[!] Capture stopped by user")

    print(f"[+] Logs written to {OUT_FILE}")


if __name__ == "__main__":
    main()
