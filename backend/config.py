from os import getenv
from datetime import time
from json import loads, dumps, decoder

from dotenv import load_dotenv
from pytz import timezone

load_dotenv()

TIMEZONE = timezone(
    "Asia/Kolkata"
)  # My Timezone. To convert time in case the code is hosted on a server with a different timezone...
LAN_SUBNET = getenv("LAN_SUBNET", "192.168.1")  # My LAN Subnet
FIRETV_PORT = int(getenv("FIRETV_PORT", "5555"))  # Default FireTV port
FIRETV_PIN = int(getenv("FIRETV_PIN", "00000"))  # FireTV Parental Lock PIN (if any)
YOGA_URL = getenv("YOGA_URL", "")  # Daily Yoga classes / subscription link

CONNECTION_KEEP_ALIVE_INTERVAL = 10

# The time range when the FireTV is the most active. 5:00 AM to 12:00 PM in my case:
CONNECTION_KEEP_ALIVE_START_TIME = time(5, 0)
CONNECTION_KEEP_ALIVE_END_TIME = time(0, 0)

CONNECTION_MAX_RETRIES = 30


# These functions are useless for now...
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
