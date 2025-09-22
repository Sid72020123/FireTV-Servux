from os import getenv
from datetime import time
from json import loads, dumps, decoder

from dotenv import load_dotenv
from pytz import timezone

load_dotenv()

TIMEZONE = timezone("Asia/Kolkata")
LAN_SUBNET = getenv("LAN_SUBNET", "192.168.1")
FIRETV_PORT = int(getenv("FIRETV_PORT", "5555"))
FIRETV_PIN = int(getenv("FIRETV_PIN", "00000"))
YOGA_URL = getenv("YOGA_URL", "")

CONNECTION_KEEP_ALIVE_INTERVAL = 10
CONNECTION_KEEP_ALIVE_START_TIME = time(5, 0)
CONNECTION_KEEP_ALIVE_END_TIME = time(0, 0)
CONNECTION_MAX_RETRIES = 30


def get_setting(key: str):
    try:
        with open("settings.json", "r") as file:
            SETTINGS = loads(file.read())
        try:
            return SETTINGS[key]
        except KeyError:
            return None
    except decoder.JSONDecodeError:
        with open("settings.json", "w") as file:
            file.write(dumps({}, indent=4))
        return None


def set_setting(key: str, value):
    with open("settings.json", "r") as file:
        SETTINGS = loads(file.read())

    SETTINGS[key] = value

    with open("settings.json", "w") as file:
        file.write(dumps(SETTINGS, indent=4))
