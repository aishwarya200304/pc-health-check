#!/usr/bin/env python3
"""
PC Health Check
---------------

A small first-step diagnostic tool for IT support work.

When a user reports "my computer is slow" or "nothing works", a support
technician usually needs the same basic facts before troubleshooting:
which operating system, how much memory and disk space is left, the
machine name, its IP address, and how long it has been running.

This script collects those facts in a few seconds and prints a tidy
report. It also saves the report to ``health-report.txt`` so it can be
attached to a support ticket.

Only the Python standard library is used, and the script runs on both
Windows and Linux.

Author: Aishwarya Pawar
"""

import os
import platform
import shutil
import socket
import sys
from datetime import datetime


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def format_gb(num_bytes):
    """Convert a byte count to a short human-readable string in GB."""
    if num_bytes is None:
        return "Unknown"
    return f"{num_bytes / (1024 ** 3):.1f} GB"


def format_uptime(seconds):
    """Convert seconds into a friendly '2 days, 3 hours, 14 minutes' string."""
    if seconds is None:
        return "Unknown"
    seconds = int(seconds)
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, _ = divmod(seconds, 60)

    parts = []
    if days:
        parts.append(f"{days} day{'s' if days != 1 else ''}")
    if hours:
        parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
    parts.append(f"{minutes} minute{'s' if minutes != 1 else ''}")
    return ", ".join(parts)


# ---------------------------------------------------------------------------
# Individual checks (each one is "best effort" - if a value cannot be read
# on a particular system, the report shows "Unknown" instead of crashing)
# ---------------------------------------------------------------------------

def get_os_info():
    """Operating system name and version."""
    return f"{platform.system()} {platform.release()} ({platform.version()})"


def get_cpu_info():
    """CPU model (where the OS exposes it) plus the logical core count."""
    model = platform.processor() or platform.machine() or "Unknown"
    cores = os.cpu_count() or "Unknown"
    return f"{model} - {cores} logical core(s)"


def get_memory_info():
    """
    Total and free memory.

    There is no cross-platform function for this in the standard library,
    so each operating system is handled separately:
      * Linux   -> read /proc/meminfo
      * Windows -> call GlobalMemoryStatusEx through ctypes
    """
    if sys.platform.startswith("linux"):
        try:
            meminfo = {}
            with open("/proc/meminfo", "r", encoding="utf-8") as f:
                for line in f:
                    key, _, value = line.partition(":")
                    # Values in /proc/meminfo are given in kB.
                    meminfo[key.strip()] = int(value.split()[0]) * 1024
            return meminfo.get("MemTotal"), meminfo.get("MemAvailable")
        except (OSError, ValueError, IndexError):
            return None, None

    if sys.platform.startswith("win"):
        try:
            import ctypes

            class MemoryStatus(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            status = MemoryStatus()
            status.dwLength = ctypes.sizeof(MemoryStatus)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                return status.ullTotalPhys, status.ullAvailPhys
        except Exception:
            return None, None

    return None, None


def get_disk_info():
    """Total, used and free space on the main drive, plus % used."""
    if sys.platform.startswith("win"):
        main_drive = os.environ.get("SystemDrive", "C:") + "\\"
    else:
        main_drive = "/"
    try:
        usage = shutil.disk_usage(main_drive)
        percent_used = (usage.used / usage.total) * 100 if usage.total else 0
        return main_drive, usage.total, usage.used, usage.free, percent_used
    except OSError:
        return main_drive, None, None, None, None


def get_local_ip():
    """
    The machine's local (LAN) IP address.

    Opening a UDP socket towards a public address makes the OS pick the
    network interface it would actually use; no data is really sent.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        try:
            return socket.gethostbyname(socket.gethostname())
        except OSError:
            return "Unknown"


def get_uptime_seconds():
    """Seconds since the machine last booted, where the OS exposes it."""
    if sys.platform.startswith("linux"):
        try:
            with open("/proc/uptime", "r", encoding="utf-8") as f:
                return float(f.read().split()[0])
        except (OSError, ValueError, IndexError):
            return None

    if sys.platform.startswith("win"):
        try:
            import ctypes

            # GetTickCount64 returns milliseconds since boot.
            return ctypes.windll.kernel32.GetTickCount64() / 1000.0
        except Exception:
            return None

    return None


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def build_report():
    """Collect everything and return the report as a single string."""
    total_mem, free_mem = get_memory_info()
    drive, total_disk, used_disk, free_disk, percent_used = get_disk_info()

    if percent_used is None:
        disk_line = "Unknown"
    else:
        disk_line = (
            f"{format_gb(total_disk)} total, {format_gb(used_disk)} used, "
            f"{format_gb(free_disk)} free ({percent_used:.0f}% used)"
        )

    lines = [
        "=" * 55,
        "PC HEALTH CHECK REPORT",
        "=" * 55,
        f"Date / time : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Hostname    : {socket.gethostname()}",
        f"OS          : {get_os_info()}",
        f"CPU         : {get_cpu_info()}",
        f"Memory      : {format_gb(total_mem)} total, {format_gb(free_mem)} free",
        f"Disk ({drive}) : {disk_line}",
        f"Local IP    : {get_local_ip()}",
        f"Uptime      : {format_uptime(get_uptime_seconds())}",
        "=" * 55,
    ]
    return "\n".join(lines)


def main():
    report = build_report()
    print(report)

    # Save the report next to this script so it can be attached to a ticket.
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "health-report.txt")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print(f"\nReport saved to: {output_path}")


if __name__ == "__main__":
    main()
