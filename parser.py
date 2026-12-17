import re
from datetime import datetime


def parse_filename(filename: str) -> dict:

    pattern = r"out-([0-9]{11})-([0-9]{8})-([0-9]{6})\.(wav|mp3)"

    match = re.fullmatch(
        pattern,
        filename,
        re.IGNORECASE
    )

    if not match:
        raise ValueError("Invalid filename format")

    phone, date, time, extension = match.groups()

    call_datetime = datetime.strptime(
        date + time,
        "%Y%m%d%H%M%S"
    )

    return {
        "phone": phone,
        "date": call_datetime.strftime("%Y-%m-%d"),
        "time": call_datetime.strftime("%H:%M:%S")
    }