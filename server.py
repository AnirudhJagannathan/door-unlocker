from flask import Flask, send_from_directory
import subprocess
import threading
import os

app = Flask(__name__, static_folder='qr_app')

@app.route('/')
def serve_index():
    return send_from_directory('qr_app', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('qr_app', filename)

@app.route('/start-validator')
def start_validator():
    def run_validator():
        subprocess.run(["python", "qr_unlock_validator.py"])
    threading.Thread(target=run_validator).start()
    return "Validator started!"

if __name__ == "__main__":
    port = 5000
    print(f"[INFO] Open http://<PC-IP>:{port} on your phone")
    app.run(host="0.0.0.0", port=port)
