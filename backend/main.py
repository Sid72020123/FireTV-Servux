import arrow
from time import sleep
from threading import Thread
from flask import Flask, render_template, request, jsonify, abort

from backend.config import (
    TIMEZONE,
    FIRETV_PIN,
    CONNECTION_KEEP_ALIVE_INTERVAL,
    CONNECTION_KEEP_ALIVE_START_TIME,
    CONNECTION_KEEP_ALIVE_END_TIME,
    CONNECTION_MAX_RETRIES,
    LAN_SUBNET,
    FIRETV_PORT,
)
from backend.firetv_remote_api import (
    run_subprocess_without_output,
    FireTVConnection,
    FireTVRemote,
)
from backend.APIs import (
    get_daily_yoga_link,
    get_status,
    update_device_connection_status,
    check_time_in_range,
)
from backend.ip_finder import get_firetv_ip

app = Flask(__name__, static_folder="templates/static")

recent_firetv_ip = get_status("firetv_ip")
if recent_firetv_ip:
    FIRETV_IP = recent_firetv_ip["IP"]
else:
    new_firetv_ip = get_firetv_ip()
    if new_firetv_ip:
        FIRETV_IP = new_firetv_ip
    else:
        FIRETV_IP = f"{LAN_SUBNET}.10:{FIRETV_PORT}"  # Default IP in case of multiple failures...

connection = FireTVConnection(fire_tv_ip=FIRETV_IP)
connection.adb_connect_firetv_ip()
connection.connect_firetv()

remote = FireTVRemote(firetv_connection=connection)

try:
    DEVICE_NAME = connection.firetv_get_device_name()
except Exception as E:
    print(f"[*] Error while getting the device name: {E}")
    DEVICE_NAME = "<unknown>"


def make_json_response(data, code):
    d = dict(data)
    d.update({"status_code": code})
    return jsonify(d)


# ----- Threads -----


def find_new_ip_and_reconnect(log=False):
    global FIRETV_IP
    new_firetv_ip = get_firetv_ip(log=log)
    if new_firetv_ip:
        FIRETV_IP = str(new_firetv_ip)
        connection.fire_tv_ip = str(new_firetv_ip)

        run_subprocess_without_output(["adb", "disconnect"])
        connection.adb_connect_firetv_ip()
        connection.connect_firetv()


def keep_connection_alive():
    global FIRETV_IP
    tries = 0
    while True:
        try:
            is_connected = connection.is_device_connected()
            if not is_connected:
                d = {"is_connected": False}
                update_device_connection_status(d)
                raise RuntimeError("Device Disconnected!")
            else:
                tries = 0
        except KeyboardInterrupt:
            print("[*] Stopping connection keep alive thread...")
            break
        except RuntimeError as E:
            print(E)
            print("[*] Connection Keep Alive Thread: Device Disconnected! Retrying...")
            # connection.adb_disconnect_firetv_ip()
            run_subprocess_without_output(
                ["adb", "disconnect"]
            )  # Disconnect everything temporarily...
            connection.adb_connect_firetv_ip()
            connection.connect_firetv()
            sleep(CONNECTION_KEEP_ALIVE_INTERVAL / 2)
            is_connected = connection.is_device_connected()
            tries += 1
        except Exception as E:
            print(f"[*] Connection Keep Alive Thread Exception: {E}")
            d = {"is_connected": False}
            update_device_connection_status(d)
        d = {"is_connected": is_connected}
        update_device_connection_status(d)
        ct = arrow.now().to(TIMEZONE).time()
        if check_time_in_range(
            ct, CONNECTION_KEEP_ALIVE_START_TIME, CONNECTION_KEEP_ALIVE_END_TIME
        ):
            sleep(CONNECTION_KEEP_ALIVE_INTERVAL)
        else:
            sleep(180 * CONNECTION_KEEP_ALIVE_INTERVAL)

        if tries >= CONNECTION_MAX_RETRIES:
            print(
                f"[*] Connection Keep Alive Thread: Max Retries [{CONNECTION_MAX_RETRIES}] Exceeded: Finding new IP..."
            )
            new_firetv_ip = get_firetv_ip()
            if new_firetv_ip:
                find_new_ip_and_reconnect(log=False)
                sleep(CONNECTION_KEEP_ALIVE_INTERVAL / 2)
            tries = 0


# ----- Main App Endpoints -----


@app.route("/")
def root():
    return render_template("index.html", dn=f"[{FIRETV_IP}] {DEVICE_NAME}")


@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


# ----- API Endpoints -----


@app.route("/api/")
def api_root():
    server_time = arrow.now().to(TIMEZONE).strftime("%d/%m/%Y %H:%M:%S")
    return make_json_response(
        {"API_status": "Online", "Version": "1", "server_time": server_time}, 200
    )


@app.route("/api/device_info")
def api_device_info():
    global DEVICE_NAME
    try:
        DEVICE_NAME = connection.firetv_get_device_name()
    except Exception:
        DEVICE_NAME = "<unknown>"
    firetv_ip = get_status("firetv_ip")
    if firetv_ip:
        DISPLAY_FIRETV_IP = firetv_ip["IP"]
    else:
        DISPLAY_FIRETV_IP = "<unknown>"
    device_info = {
        "device_name": DEVICE_NAME,
        "device_version": connection.firetv_get_device_version(),
        "device_model": connection.firetv_get_device_model(),
        "firetv_ip": firetv_ip["IP"] if firetv_ip else "<unknown>",
        "device_name_display": f"[{DISPLAY_FIRETV_IP}] {DEVICE_NAME}",
    }
    return make_json_response(device_info, 200)


@app.route("/api/device_connection_status")
def api_is_device_connected():
    status = get_status("device_connection")
    return make_json_response(status, 200)


@app.route("/api/nav/<string:t>")
def api_nav(t):
    if t == "up":
        r = remote.up_key()
    elif t == "down":
        r = remote.down_key()
    elif t == "left":
        r = remote.left_key()
    elif t == "right":
        r = remote.right_key()

    elif t == "sel":
        r = remote.select_key()
    elif t == "ent":
        r = remote.enter_key()
    elif t == "bksp":
        r = remote.backspace_key()

    return make_json_response({"command_response": r}, 200)


@app.route("/api/system/<string:t>")
def api_system_control(t):
    if t == "home":
        r = remote.home_key()
    elif t == "back":
        r = remote.back_key()
    elif t == "menu":
        r = remote.menu_key()

    elif t == "sleep":
        r = remote.sleep_firetv()
    elif t == "wake":
        r = remote.wake_firetv()
    elif t == "reboot":
        r = connection.reboot_firetv()

    elif t == "enter_pin":
        r = remote.firetv_enter_pin(FIRETV_PIN)

    elif t == "screenshot":
        r = connection.firetv_screenshot("templates/static/screenshots/screenshot.png")

    elif t == "find_ip":
        r = find_new_ip_and_reconnect(log=True)

    return make_json_response({"command_response": r}, 200)


@app.route("/api/input_text")
def api_system_input_text():
    raw_text = request.args.get("text")
    if raw_text is None:
        abort(400, "missing parameters")

    text = str(raw_text).strip()
    r = remote.firetv_input_text(text)

    return make_json_response({"command_response": r}, 200)


@app.route("/api/media/<string:t>")
def api_media(t):
    if t == "play":
        r = remote.play_key()
    elif t == "next":
        r = remote.next_key()
    elif t == "previous":
        r = remote.previous_key()
    elif t == "rewind":
        r = remote.rewind_key()
    elif t == "fast_forward":
        r = remote.fast_forward_key()

    return make_json_response({"command_response": r}, 200)


@app.route("/api/apps/<string:t>")
def api_apps(t):
    if t == "settings":
        r = remote.launch_settings()
    elif t == "youtube":
        r = remote.launch_youtube()
    elif t == "primevideo":
        r = remote.launch_prime_video()
    elif t == "jiohotstar":
        r = remote.launch_jio_hotstar()
    elif t == "yoga":
        link_data = get_daily_yoga_link()
        if link_data:
            if link_data["success"]:
                r = remote.launch_youtube(url=link_data["redirect_location"])
            else:
                r = remote.launch_youtube()
        else:
            r = remote.launch_youtube()

    return make_json_response({"command_response": r}, 200)


@app.route("/api/get_logs/<string:t>")
def get_logs(t):
    r = ""
    if t == "ip_finder":
        with open("status/ip_log.txt", "r") as file:
            r = file.read()
    if r == "":
        return jsonify({"logs": "&lt;No logs found&gt;"})
    return jsonify({"logs": r})


@app.route("/logs")
def display_logs():
    return render_template("logs.html", dn=f"[{FIRETV_IP}] {DEVICE_NAME}")


if __name__ == "__main__":
    debug = False  # Set 'True' while testing...
    Thread(target=keep_connection_alive).start()
    app.run(host="0.0.0.0", port=7777, debug=debug)
