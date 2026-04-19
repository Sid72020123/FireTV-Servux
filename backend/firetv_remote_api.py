# import os
from time import sleep
import subprocess
from ppadb.client import Client as AdbClient


def run_subprocess_without_output(commands: list):
    return subprocess.run(
        commands,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def firetv_input_escape(text: str) -> str:
    """
    Convert normal text into FireTV/ADB safe text for `input text`.
    """
    replacements = {
        "+": "\\+",
        "&": "\\&",
        "|": "\\|",
        "<": "\\<",
        ">": "\\>",
        ";": "\\;",
        "(": "\\(",
        ")": "\\)",
        "'": "\\'",
        '"': '\\"',
    }

    escaped = ""
    for ch in text:
        if ch in replacements:
            escaped += replacements[ch]
        else:
            escaped += ch
    escaped = escaped.replace(
        " ", "%s"
    )  # Required whenever there is a space in the string
    return escaped


class FireTVConnection:
    def __init__(
        self,
        fire_tv_ip: str,
        adb_client_host: str = "127.0.0.1",
        adb_client_port: int = 5037,
    ):
        self.fire_tv_ip = fire_tv_ip
        self.adb_client_host = adb_client_host
        self.adb_client_port = adb_client_port

        print(
            f"[*] New FireTVConnection instance -> IP: {fire_tv_ip} with ADB IP: {adb_client_host}:{adb_client_port}"
        )

        self.adb_client_connection = None
        self.adb_device = None

        # Other Config:
        self.retry = True  # Retry after connection loss
        self.max_retries = 2

    def adb_connect_firetv_ip(self):
        return run_subprocess_without_output(["adb", "connect", self.fire_tv_ip])
        # return os.system(f"adb connect {self.fire_tv_ip}")

    def adb_disconnect_firetv_ip(self):
        return run_subprocess_without_output(["adb", "disconnect", self.fire_tv_ip])
        # return os.system(f"adb disconnect {self.fire_tv_ip}")

    def connect_firetv(self) -> None:
        self.adb_client_connection = AdbClient(
            host=self.adb_client_host, port=self.adb_client_port
        )
        self.adb_device = self.adb_client_connection.device(self.fire_tv_ip)

    def is_device_connected(self) -> bool:
        try:
            devices = self.adb_client_connection.devices()
            if not devices:
                return False
            else:
                for d in devices:
                    if d.serial == self.fire_tv_ip:
                        if d.get_state() == "device":
                            return True
                        else:
                            return False
            return False
        except RuntimeError:
            return False

    def _firetv_run_shell_command(self, command: str):
        result = None
        c = 0
        while c < self.max_retries:
            try:
                result = self.adb_device.shell(command)
                break
            except RuntimeError as E:
                print(
                    f"[*] FireTV Remote --> Runtime Error: {E}\nRetry Enabled: {self.retry}\tCurrent Attempt Count: {c + 1}"
                )
                if self.retry:
                    self.adb_connect_firetv_ip()
                    self.connect_firetv()
                else:
                    break
                sleep(0.5)
            except AttributeError as ae:
                print(f"[*] FireTV Remote --> Attribute Error: {ae}")
            c += 1
        return str(result).strip()

    def reboot_firetv(self):
        # return self.adb_device.shell("reboot")
        return self._firetv_run_shell_command("reboot")

    def firetv_get_installed_packages(self):
        # return self.adb_device.shell("pm list packages")
        return self._firetv_run_shell_command("pm list packages")

    def firetv_get_device_model(self):
        # return self.adb_device.shell("getprop ro.product.model")
        return self._firetv_run_shell_command("getprop ro.product.model")

    def firetv_get_device_version(self):
        # return self.adb_device.shell("getprop ro.build.version.release")
        return self._firetv_run_shell_command("getprop ro.build.version.release")

    def firetv_get_device_name(self):
        return self._firetv_run_shell_command("settings get global device_name")

    def firetv_screenshot(self, result_file_path="screenshot.png"):
        result = self.adb_device.screencap()
        # result = raw_result.replace(b'\r\n', b'\n')
        with open(result_file_path, "wb") as file:
            file.write(result)


class FireTVRemote:
    def __init__(self, firetv_connection: FireTVConnection):
        self.firetv_connection = firetv_connection

        self.firetv_adb_client = self.firetv_connection.adb_client_connection
        self.firetv_adb_device = self.firetv_connection.adb_device

        # Other config:
        self.retry = True
        self.max_tries = 5

    def input_keyevent(self, key: int):
        result = None
        c = 0
        while c < self.max_tries:
            try:
                # result = self.firetv_adb_device.shell(f"input keyevent {key}")
                result = self.firetv_adb_device.input_keyevent(key)
                break
            except Exception as E:
                print(
                    f"[*] FireTV Remote --> KeyEvent Error: {E}\nRetry Enabled: {self.retry}\tCurrent Attempt Count: {c + 1}"
                )
                if self.retry:
                    self.firetv_connection.adb_connect_firetv_ip()
                    self.firetv_connection.connect_firetv()
                else:
                    break
                sleep(0.5)
            c += 1
        return result

    # Basic Navigation:
    def up_key(self):
        return self.input_keyevent(19)  # UP

    def down_key(self):
        return self.input_keyevent(20)  # DOWN

    def left_key(self):
        return self.input_keyevent(21)  # LEFT

    def right_key(self):
        return self.input_keyevent(22)  # RIGHT

    def select_key(self):
        return self.input_keyevent(23)  # SELECT / OK

    def enter_key(self):
        return self.input_keyevent(66)  # ENTER

    def backspace_key(self):
        return self.input_keyevent(67)  # BACKSPACE

    # System Buttons:
    def home_key(self):
        return self.input_keyevent(3)  # HOME

    def back_key(self):
        return self.input_keyevent(4)  # BACK

    def menu_key(self):
        return self.input_keyevent(82)  # MENU / OPTIONS

    def power_key(self):
        return self.input_keyevent(26)  # POWER (if supported)

    # Media Controls:
    def play_key(self):
        return self.input_keyevent(85)  # PLAY / PAUSE

    def next_key(self):
        return self.input_keyevent(87)  # NEXT

    def previous_key(self):
        return self.input_keyevent(88)  # PREVIOUS

    def rewind_key(self):
        return self.input_keyevent(89)  # REWIND

    def fast_forward_key(self):
        return self.input_keyevent(90)  # FAST FORWARD

    # Sleep and Wake Up:
    def sleep_firetv(self):
        self.input_keyevent(223)  # SLEEP

    def wake_firetv(self):
        self.input_keyevent(224)  # WAKE
        self.home_key()  # Press Home key just for fail-safe case...

    # Text Input:
    def firetv_input_text(self, text: str):
        # print(f'input text "{firetv_input_escape(text)}"')
        # result self.firetv_connection._firetv_run_shell_command(f'input text "{firetv_input_escape(text)}"')
        try:
            result = self.firetv_adb_device.input_text(firetv_input_escape(text))
        except Exception as e:
            print(f"[*] FireTV Remote --> Input Text Error: {e}")
            result = "None"
        return result

    def firetv_enter_pin(self, pin: int):
        # self.firetv_connection._firetv_run_shell_command(
        #     "input keyevent KEYCODE_DPAD_CENTER"
        # ) # Doesn't work!
        return self.firetv_input_text(str(pin))
        # self.firetv_connection._firetv_run_shell_command("input keyevent KEYCODE_ENTER")

    # Launch / Force-stop Apps:
    def launch_app(self, app_name: str, options: str = ""):
        # return self.firetv_connection._firetv_run_shell_command(
        #     f"monkey -p {app_name} -c android.intent.category.LAUNCHER 1"
        # )
        try:
            result = self.firetv_connection._firetv_run_shell_command(
                f"am start -p {app_name}"
            )
        except Exception as e:
            print(f"[*] FireTV Remote --> Launch App Error: {e}")
            result = self.firetv_connection._firetv_run_shell_command(
                f"monkey -p {app_name} -c android.intent.category.LAUNCHER 1"
            )
        return result

    def force_stop_app(self, app_name: str):
        return self.firetv_connection._firetv_run_shell_command(
            f"am force-stop {app_name}"
        )

    def launch_youtube(self, url=None):
        if not url:
            return self.launch_app("com.amazon.firetv.youtube")
        else:
            return self.firetv_connection._firetv_run_shell_command(
                f'am start -a android.intent.action.VIEW -d "{url}" com.amazon.firetv.youtube'
            )

    def launch_settings(self):
        return self.firetv_connection._firetv_run_shell_command(
            "am start -a android.settings.SETTINGS"
        )

    def launch_jio_hotstar(self):
        return self.launch_app("in.startv.hotstar")

    def launch_prime_video(self):
        return self.launch_app("com.amazon.avod")
