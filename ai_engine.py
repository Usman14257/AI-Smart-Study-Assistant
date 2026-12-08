import requests

BACKEND_URL = "https://YOUR-BACKEND-URL.onrender.com/ask"

def ask_ai(question):
    try:
        response = requests.post(
            BACKEND_URL,
            json={"question": question},
            timeout=60
        )

        response.raise_for_status()
        data = response.json()

        return data.get("answer", "No answer received.")

    except requests.RequestException:
        return "Unable to connect to AI server. Please try again."
