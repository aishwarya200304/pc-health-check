# PC Health Check

A small Python tool that collects the basic facts about a computer — operating system, CPU, memory, disk space, IP address, and uptime — and prints a tidy report that is also saved to a text file.

## Why I built it

In IT support, troubleshooting almost always starts with the same questions: *What operating system is this? Is the disk full? How much memory is free? What is the machine called, and what is its IP address? How long has it been since it was restarted?*

A full or nearly full disk, very low free memory, or a machine that has not been restarted in weeks explains a lot of "my computer is slow" tickets. This script is the first step I would run before troubleshooting: it gathers those answers in a few seconds, in one consistent format, so nothing basic gets missed.

The saved report (`health-report.txt`) can be attached to a support ticket, so the next technician who picks up the ticket can see the machine's state right away instead of asking the user the same questions again.

## What it checks

- Operating system name and version
- Hostname (computer name)
- CPU information and number of logical cores
- Total and free memory (best effort — see below)
- Disk usage for the main drive: total, used, free, and percent used
- Local (LAN) IP address
- Uptime — how long the machine has been running since it was last started

## How to run it

You only need Python 3 — no extra packages. The script uses only the Python standard library.

**Windows**

```
python pc_health_check.py
```

**Linux / macOS terminal**

```
python3 pc_health_check.py
```

The report is printed on screen and saved to `health-report.txt` in the same folder as the script.

## Sample output

Real output from running the script (on a Linux machine):

```
=======================================================
PC HEALTH CHECK REPORT
=======================================================
Date / time : 2026-12-03 22:29:56
Hostname    : htch-runtime
OS          : Linux 7.0.0-44-generic (#1 SMP PREEMPT_DYNAMIC Fri Nov  6 01:23:31 UTC 2026)
CPU         : x86_64 - 4 logical core(s)
Memory      : 7.7 GB total, 0.5 GB free
Disk (/) : 7.5 GB total, 0.1 GB used, 7.4 GB free (1% used)
Local IP    : 198.19.0.2
Uptime      : 51 minutes
=======================================================
```

The full sample is also in [`sample-report.txt`](sample-report.txt).

## How it works

- Disk space uses `shutil.disk_usage`, and the local IP is found with a standard `socket` technique that asks the operating system which network interface it would use (no data is actually sent).
- Memory and uptime are handled per operating system, because the standard library has no single cross-platform function for them: on Linux the script reads `/proc/meminfo` and `/proc/uptime`; on Windows it calls the Windows API (`GlobalMemoryStatusEx` and `GetTickCount64`) through `ctypes`.
- Every check is "best effort": if a value cannot be read on a particular machine, the report shows `Unknown` for that line instead of the script crashing. A diagnostic tool should never fail on the machine that is already having problems.

## Skills demonstrated

- **Python** — writing a complete, commented script using only the standard library (`platform`, `socket`, `shutil`, `ctypes`, `datetime`)
- **System diagnostics** — knowing which system facts matter at the start of troubleshooting, and how to read them on Windows and Linux
- **Cross-platform thinking** — handling the differences between operating systems instead of assuming one
- **Documentation** — a README and sample output so anyone can understand and run the tool without help

## What I learned / next steps

- I learned that some information (like memory and uptime) has no single cross-platform call, so a real support tool has to handle each operating system separately and fail gracefully.
- Next step: build a **C# WinForms version** with a simple window — a "Run check" button and the results in a list — because many support environments are Windows-based and a non-technical user is more comfortable clicking a button than running a command.
- Other ideas: flag warnings in the report (for example, disk more than 90% full or uptime longer than 30 days), and add the computer's logged-in user and network adapter name.

## Author

Aishwarya Pawar — Toronto, Canada
Junior Software Engineer / IT Support candidate
