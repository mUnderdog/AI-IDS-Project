from flask import Flask, render_template_string
import pandas as pd
import joblib
import os
from datetime import datetime, timedelta

# --- CONFIG ---
LOG_PATH = r"D:\Disk D\Study Material\AI & ML\AI_IDS Project\packet_sniffer/packet_logs.csv"
MODEL_PATH = r"D:\Disk D\Study Material\AI & ML\AI_IDS Project\models\xgboost_model.pkl"
REFRESH_INTERVAL = 300

# --- FLASK SETUP ---
app = Flask(__name__)

# --- LOAD MODEL ---
model = joblib.load(MODEL_PATH)

# --- HTML TEMPLATE ---
TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>AI IDS Log Analysis</title>
    <meta http-equiv="refresh" content="{{ refresh_interval }}">
    <link href="https://fonts.googleapis.com/css2?family=VT323&display=swap" rel="stylesheet">
    <style>
        body { 
            font-family: 'VT323', monospace; 
            background-color: #000; 
            color: #00ff00; 
            text-align: center; 
            background-image:
                linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.25) 50%),
                linear-gradient(90deg, rgba(255, 0, 0, 0.06), rgba(0, 255, 0, 0.02), rgba(0, 0, 255, 0.06));
            background-size: 100% 2px, 3px 100%;
            margin: 0;
            padding: 20px;
            font-size: 1.2rem;
        }
        
        /* Scanline Overlay */
        body::before {
            content: " ";
            display: block;
            position: absolute;
            top: 0;
            left: 0;
            bottom: 0;
            right: 0;
            background: linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.25) 50%), linear-gradient(90deg, rgba(255, 0, 0, 0.06), rgba(0, 255, 0, 0.02), rgba(0, 0, 255, 0.06));
            z-index: 2;
            background-size: 100% 2px, 3px 100%;
            pointer-events: none;
        }

        h1 { 
            color: #00ff00; 
            font-family: 'VT323', monospace; 
            text-transform: uppercase; 
            text-shadow: 0 0 5px #00ff00;
        }
        
        h1::after {
            content: '_';
            animation: blink 1s step-end infinite;
        }
        
        @keyframes blink {
            50% { opacity: 0; }
        }

        h2 {
            color: #008800;
            font-family: 'VT323', monospace;
            margin-top: 40px;
            border-bottom: 1px solid #008800;
            display: inline-block;
            padding-bottom: 5px;
        }
        
        table { 
            width: 80%; 
            margin: 20px auto; 
            border-collapse: collapse; 
            background: #000;
            border: 1px solid #00ff00;
            font-family: 'VT323', monospace;
            box-shadow: 0 0 10px #00ff00;
        }
        
        th, td { 
            border: 1px solid #00ff00; 
            padding: 10px; 
            text-align: left;
        }
        
        th { 
            background-color: #001100; 
            color: #00ff00; 
            font-weight: bold;
            text-transform: uppercase;
        }
        
        tr:hover { background-color: #002200; }
        .normal { color: #00ff00; font-weight: bold; }
        .attack { color: #ff0000; font-weight: bold; text-shadow: 0 0 5px #ff0000; animation: flash 1s infinite alternate; }
        
        @keyframes flash {
            from { opacity: 1; }
            to { opacity: 0.5; }
        }
        
        p { color: #008800; font-size: 1rem; }
    </style>
</head>
<body>
    <h1>AI-Powered IDS Log Analysis</h1>
    <p>Last updated: {{ last_updated }}</p>
    <p>Auto-refreshing every {{ refresh_interval / 60 }} minutes</p>

    <h2>Summary (Last 2 Days)</h2>
    <table>
        <tr><th>Total Logs</th><td>{{ total_logs }}</td></tr>
        <tr><th>Normal Traffic</th><td class="normal">{{ normal_count }}</td></tr>
        <tr><th>Detected Attacks</th><td class="attack">{{ attack_count }}</td></tr>
        <tr><th>Most Common Attack Type</th><td>{{ top_attack }}</td></tr>
    </table>

    <h2>Recent 10 Predictions</h2>
    <table>
        <tr>
            {% for col in table_columns %}
                <th>{{ col }}</th>
            {% endfor %}
        </tr>
        {% for row in recent_rows %}
        <tr>
            {% for col in table_columns %}
                <td>{{ row[col] }}</td>
            {% endfor %}
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""

# --- HELPER FUNCTION ---
def load_and_analyze():
    if not os.path.exists(LOG_PATH):
        return None

    df = pd.read_csv(LOG_PATH)

    # Ensure there's a timestamp
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        two_days_ago = datetime.now() - timedelta(days=2)
        df = df[df['timestamp'] >= two_days_ago]

    if df.empty:
        return None

    # Drop any non-feature columns like timestamp or IPs
    X = df.select_dtypes(include=['float64', 'int64'])

    # Predict attack/normal
    preds = model.predict(X)
    df['prediction'] = preds

    # Basic counts
    total_logs = len(df)
    attack_count = (df['prediction'] != 'normal').sum()
    normal_count = total_logs - attack_count

    # Most common attack
    top_attack = df['prediction'].value_counts().idxmax()

    # Last 10 rows
    recent_rows = df.tail(10).to_dict(orient='records')

    return {
        'total_logs': total_logs,
        'attack_count': attack_count,
        'normal_count': normal_count,
        'top_attack': top_attack,
        'recent_rows': recent_rows,
        'table_columns': df.columns.tolist(),
        'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

# --- ROUTE ---
@app.route('/')
def home():
    analysis = load_and_analyze()
    if not analysis:
        return "<h2 style='color:red;'>No valid logs found for the last 2 days!</h2>"

    return render_template_string(TEMPLATE, refresh_interval=REFRESH_INTERVAL, **analysis)

# --- RUN APP ---
if __name__ == '__main__':
    app.run(debug=True)
