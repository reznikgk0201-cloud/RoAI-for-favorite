
import os
import hmac
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

ROAI_API_KEY = os.getenv("ROAI_API_KEY", "")
UPSTREAM_URL = os.getenv("ROAI_UPSTREAM_URL", "")
UPSTREAM_API_KEY = os.getenv("ROAI_UPSTREAM_API_KEY", "")


@app.get("/")
def home():
    return jsonify({
        "name": "RoAI API",
        "status": "online"
    })


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/v1/videos/generations")
def generate_video():
    key = request.headers.get("X-RoAI-Key", "")

    if not ROAI_API_KEY or not hmac.compare_digest(key, ROAI_API_KEY):
        return jsonify({"error": "Unauthorized"}), 401

    if not UPSTREAM_URL:
        return jsonify({"error": "Provider not configured"}), 503

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    headers = {"Content-Type": "application/json"}

    if UPSTREAM_API_KEY:
        headers["Authorization"] = f"Bearer {UPSTREAM_API_KEY}"

    try:
        response = requests.post(
            UPSTREAM_URL,
            json=data,
            headers=headers,
            timeout=180
        )

        try:
            result = response.json()
        except ValueError:
            result = {"message": response.text[:4000]}

        return jsonify({
            "provider_status": response.status_code,
            "data": result
        }), response.status_code

    except requests.RequestException:
        return jsonify({"error": "Provider unavailable"}), 502


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000))
    )
