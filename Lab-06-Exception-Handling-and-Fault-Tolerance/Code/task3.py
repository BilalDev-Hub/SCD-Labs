"""TASK 3 - Fault-tolerant API fetch with retries and fallback."""
import time
import requests
from requests.exceptions import Timeout, ConnectionError, HTTPError, JSONDecodeError

API_URL = "https://official-joke-api.appspot.com/jokes/random"
FALLBACK = {"status": "fallback", "data": None}


def safe_fetch(url=API_URL, retries=3, delay=1, timeout=3):
    """Fetch JSON from `url`. Retry `retries` times, `delay` seconds apart.
    Returns {"status": "success", "data": <json>} or the fallback value."""
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            data = response.json()
            return {"status": "success", "data": data}
        except Timeout:
            print(f"[Attempt {attempt}/{retries}] Timeout error")
        except ConnectionError:
            print(f"[Attempt {attempt}/{retries}] Connection error")
        except HTTPError as e:
            print(f"[Attempt {attempt}/{retries}] HTTP status error: {e}")
        except (JSONDecodeError, ValueError):
            print(f"[Attempt {attempt}/{retries}] Invalid JSON received")
        except Exception as e:
            print(f"[Attempt {attempt}/{retries}] Unexpected error: {e}")

        if attempt < retries:
            time.sleep(delay)

    print("All retries failed. Returning fallback value.")
    return dict(FALLBACK)


if __name__ == "__main__":
    print(safe_fetch())
