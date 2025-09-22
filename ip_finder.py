import socket

from config import LAN_SUBNET, FIRETV_PORT
from APIs import set_status, get_status

TIMEOUT = 0.5


def find_firetv_ip(ip=None):
    if ip:
        try:
            print(f"[*] FireTV IP Finder: Checking default IP - {ip}")
            socket.create_connection((ip, FIRETV_PORT), timeout=TIMEOUT).close()
            print(f"[*] FireTV IP Finder: Device online at default IP - {ip}")
            return ip
        except Exception:
            pass

    for i in range(1, 255):
        ip = f"{LAN_SUBNET}.{i}"
        try:
            print(f"[*] FireTV IP Finder: Checking IP - {ip}:{FIRETV_PORT}")
            s = socket.create_connection((ip, FIRETV_PORT), timeout=TIMEOUT)
            s.close()
            print(f"[*] FireTV IP Finder: Device found at IP - {ip}:{FIRETV_PORT}")
            return f"{ip}:{FIRETV_PORT}"  # Directly return the first occurrence...
        except Exception:
            pass
    print("[*] FireTV IP Finder: No device found online!")
    return None


def get_firetv_ip():
    FIRETV_IP_STATUS = get_status("firetv_ip")
    if FIRETV_IP_STATUS:
        firetv_ip = find_firetv_ip(FIRETV_IP_STATUS["IP"])
    else:
        firetv_ip = find_firetv_ip()

    if firetv_ip:
        FIRETV_IP_STATUS = {"IP": firetv_ip}
        set_status("firetv_ip", FIRETV_IP_STATUS)
        return firetv_ip
    else:
        return None
