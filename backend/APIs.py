import arrow
from requests import get
from datetime import time
from json import loads, dumps, decoder

from backend.config import TIMEZONE, YOGA_URL


def get_status(file_name: str):
    try:
        with open(f"status/{file_name}.json", "r") as file:
            DATA = loads(file.read())
        return DATA
    except (decoder.JSONDecodeError, FileNotFoundError):
        with open(f"status/{file_name}.json", "w") as file:
            file.write(dumps({}, indent=4))
        return None


def set_status(file_name: str, data: dict):
    with open(f"status/{file_name}.json", "w") as file:
        file.write(dumps(data, indent=4))


def update_device_connection_status(s):
    s.update({"last_updated": arrow.now().to(TIMEZONE).strftime("%d/%m/%Y %H:%M:%S")})
    set_status("device_connection", s)


def get_daily_yoga_link():
    """Daily Yoga Subscription / Daily Yoga classes link"""
    status = get_status("yoga_link")
    if not status:
        status = {"last_updated": "", "redirect_location": "", "success": False}

    # last_updated = status["last_updated"]
    current_date = arrow.now().to(TIMEZONE).strftime("%d/%m/%Y %H:%M:%S")
    # if (current_date != last_updated) or status["redirect_location"] == "":
    response = get(YOGA_URL, allow_redirects=False)
    success = False
    if response.status_code in [301, 302]:
        redirect_location = response.headers.get("Location")
        success = True
    else:
        redirect_location = status["redirect_location"]
    if redirect_location != status["redirect_location"]:
        status["last_updated"] = current_date
        status["redirect_location"] = redirect_location
        status["success"] = success
        set_status("yoga_link", status)
    return status


def check_time_in_range(t: time, start: time, end: time):
    if start <= end:
        return start <= t <= end
    return t >= start or t <= end
