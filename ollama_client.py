
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "gemma3:4b"


def ask_ai(prompt):

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,

        # Keep Gemma loaded in memory
        "keep_alive": "10m",

        # Control response length and processing
        "options": {
            "num_predict": 500,
            "temperature": 0.2
        }
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        return result.get("response", "")

    except requests.exceptions.ConnectionError:
        return "ERROR: Ollama is not running."

    except requests.exceptions.Timeout:
        return "ERROR: AI response timed out."

    except requests.exceptions.RequestException as error:
        return f"ERROR: {error}"
