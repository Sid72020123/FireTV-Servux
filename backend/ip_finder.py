"""
Very simple FireTV IP finder. This is a slow process. Maybe I should have created a few threads to check many IPs and ports over the LAN subnet at the same time to make it faster?
"""

import socket
import arrow

from backend.config import LAN_SUBNET, FIRETV_PORT, TIMEZONE
from backend.APIs import set_status, get_status

TIMEOUT = 0.5


def clear_logs():
    with open("status/ip_log.txt", "w") as file:
        file.write("")


def add_log_to_file(text):
    with open("status/ip_log.txt", "a+") as file:
        file.write(
            f"<i class='color-cyan'>[{arrow.now().to(TIMEZONE).strftime("%d/%m/%Y %H:%M:%S")}]</i> {text}<br>"
        )


def find_firetv_ip(ip=None, l=False):
    if l:
        clear_logs()
    if ip:
        try:
            print(f"[*] FireTV IP Finder: Checking default IP - {ip}")
            if l:
                add_log_to_file(f"Checking default IP - {ip}")
            socket.create_connection((ip, FIRETV_PORT), timeout=TIMEOUT).close()
            print(f"[*] FireTV IP Finder: Device online at default IP - {ip}")
            if l:
                add_log_to_file(f"Device online at default IP - {ip}")
            return ip
        except Exception:
            pass
    if l:
        add_log_to_file(f"Device not found online at default IP - {ip}")
        add_log_to_file("Scanning LAN subnet for FireTV...")
    for i in range(1, 255):
        ip = f"{LAN_SUBNET}.{i}"
        try:
            print(f"[*] FireTV IP Finder: Checking IP - {ip}:{FIRETV_PORT}")
            if l:
                add_log_to_file(f"Checking IP - {ip}:{FIRETV_PORT}")
            s = socket.create_connection((ip, FIRETV_PORT), timeout=TIMEOUT)
            s.close()
            print(f"[*] FireTV IP Finder: Device found at IP - {ip}:{FIRETV_PORT}")
            if l:
                add_log_to_file(f"Device found at IP - {ip}:{FIRETV_PORT}")
            return f"{ip}:{FIRETV_PORT}"  # Directly return the first occurrence...
        except Exception:
            pass
    print("[*] FireTV IP Finder: No device found online!")
    if l:
        add_log_to_file("No device found online!")
    return None


def get_firetv_ip(log=False):
    FIRETV_IP_STATUS = get_status("firetv_ip")
    if FIRETV_IP_STATUS:
        firetv_ip = find_firetv_ip(FIRETV_IP_STATUS["IP"], l=log)
    else:
        firetv_ip = find_firetv_ip(l=log)

    if firetv_ip:
        FIRETV_IP_STATUS = {"IP": firetv_ip}
        set_status("firetv_ip", FIRETV_IP_STATUS)
        return firetv_ip
    else:
        return None
