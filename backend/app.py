import os
import requests
from dotenv import load_dotenv
from flask_cors import CORS

load_dotenv()
from flask import Flask, request, jsonify

app = Flask(__name__)
CORS(app)

@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "AI Study Assistant Backend is running"})

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()

    if not question:
        return jsonify({"error": "Question is required"}), 400

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return jsonify({"error": "AI service is not configured"}), 500

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "openai/gpt-oss-20b",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an AI Smart Study Assistant. Explain topics in simple English with examples."
                    },
                    {"role": "user", "content": question}
                ],
                "temperature": 0.7,
                "max_tokens": 3000
            },
            timeout=60
        )

        response.raise_for_status()
        result = response.json()

        answer = result["choices"][0]["message"]["content"]
        return jsonify({"answer": answer})

    except requests.RequestException:
        return jsonify({"error": "AI service is temporarily unavailable"}), 502
    except (KeyError, IndexError, ValueError):
        return jsonify({"error": "Invalid response from AI service"}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
