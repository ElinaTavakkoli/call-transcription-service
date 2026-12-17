import requests


def send_to_api(url: str, payload: dict):

    response = requests.post(
        url,
        json=payload,
        timeout=15,
        allow_redirects=False
    )

    response.raise_for_status()

    if not 200 <= response.status_code < 300:
        raise requests.HTTPError(
            f"Unexpected status: {response.status_code}"
        )

    return response.status_code

if __name__ == "__main__":

    url = "https://webhook.site/f0425a05-dfee-48d6-bbb4-0153233815b3"

    payload = {
        "phone": "09000000000",
        "date": "2026-12-09",
        "time": "14:30:15",
        "transcript": "سلام، این یک تماس آزمایشی است."
    }

    status = send_to_api(url, payload)

    print(f"API response status: {status}")