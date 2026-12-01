import concurrent.futures
import csv
import io
import os
import socket
import ssl
import sys
import threading
import time
import urllib.request

OUT_DIR = "/data/data/com.termux/files/home/Freenetvt-WG/sstp_output"
ALL_FILE = os.path.join(OUT_DIR, "sstp_candidates.txt")
LEGACY_ALL = os.path.join(OUT_DIR, "sstp_all.txt")
TOP5_FILE = os.path.join(OUT_DIR, "sstp_top5.txt")

L2TP_ALL_FILE = os.path.join(OUT_DIR, "l2tp_candidates.txt")
L2TP_TOP5_FILE = os.path.join(OUT_DIR, "l2tp_top5.txt")

VPN_GATE_URLS = [
    "https://www.vpngate.net/api/iphone/",
    "http://www.vpngate.net/api/iphone/",
]
TIMEOUT = 2.5
WORKERS = 25
L2TP_PORTS = (1701, 500, 4500)

# ANSI Colors (Green & Beetroot/Burgundy Red)
C_RESET = "\033[0m"
C_BOLD = "\033[1m"
C_GREEN = "\033[38;5;46m"
C_GREEN_DIM = "\033[38;5;40m"
C_BEET = "\033[38;5;125m"     # رنگ قرمز چغندری / جیگری
C_BEET_TEXT = "\033[38;5;161m"
C_CYAN = "\033[96m"
C_DIM = "\033[2m"

PRINT_LOCK = threading.Lock()


def render_box(proto, target_str, ok, ms=None):
    status_txt = f"{C_BOLD}{C_GREEN}{ms} ms{C_RESET}" if ok else f"{C_BEET_TEXT}TIMEOUT{C_RESET}"
    plain_inner = f" [{proto}] {target_str} "
    width = len(plain_inner)
    if ok:
        b = C_GREEN_DIM
        t = f"{C_BOLD}{C_GREEN}"
    else:
        b = C_BEET
        t = C_BEET_TEXT

    top = f"{b}╭{'─' * width}╮{C_RESET}"
    mid = f"{b}│{C_RESET}{t}{plain_inner}{C_RESET}{b}│{C_RESET}  {status_txt}"
    bot = f"{b}╰{'─' * width}╯{C_RESET}"
    with PRINT_LOCK:
        print(f"{top}\n{mid}\n{bot}", flush=True)


def fetch_targets():
    targets = []
    seen = set()
    for url in VPN_GATE_URLS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=12) as resp:
                raw = resp.read().decode("utf-8", errors="ignore")
            lines = [ln for ln in raw.splitlines() if ln and not ln.startswith("*") and not ln.startswith("#")]
            if not lines:
                continue
            reader = csv.reader(io.StringIO("\n".join(lines)))
            for row in reader:
                if len(row) < 2:
                    continue
                ip = row[1].strip() if len(row) > 1 and row[1].strip().count(".") == 3 else ""
                if not ip:
                    for cell in row:
                        c = cell.strip()
                        if c.count(".") == 3 and all(p.isdigit() for p in c.split(".")):
                            ip = c
                            break
                if not ip:
                    continue
                port = 443
                for cell in row:
                    c = cell.strip()
                    if c.isdigit() and 1 <= int(c) <= 65535 and int(c) in (443, 8443, 992, 5555, 1194, 4443):
                        port = int(c)
                        break
                key = f"{ip}:{port}"
                if key not in seen:
                    seen.add(key)
                    targets.append((ip, port))
            if targets:
                return targets
        except Exception:
            continue
    return targets


def probe_l2tp_ip(ip):
    ike_packet = b"\x00" * 8 + b"\x01\x10\x02\x00" + b"\x00" * 16
    for port in L2TP_PORTS:
        start = time.perf_counter()
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.settimeout(TIMEOUT)
                sock.sendto(ike_packet if port in (500, 4500) else b"\xff\x02\x00\x0a\x00\x00\x00\x00\x00\x00", (ip, port))
                sock.recvfrom(256)
                ms = int((time.perf_counter() - start) * 1000)
                render_box("L2TP", f"{ip}:{port}", True, ms)
                return (ms, ip, port)
        except Exception:
            continue
    render_box("L2TP", f"{ip}:1701", False)
    return None


def probe_sstp_ip(item):
    ip, port = item
    start = time.perf_counter()
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        with socket.create_connection((ip, port), timeout=TIMEOUT) as sock:
            sock.settimeout(TIMEOUT)
            with ctx.wrap_socket(sock, server_hostname=ip) as ssock:
                ms = int((time.perf_counter() - start) * 1000)
                render_box("SSTP", f"{ip}:{port}", True, ms)
                return (ms, ip, port)
    except Exception:
        render_box("SSTP", f"{ip}:{port}", False)
        return None


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"{C_CYAN}{C_BOLD}=== Freenetvt L2TP + SSTP Live Box Scanner ==={C_RESET}")
    print("Fetching VPN Gate list...")
    targets = fetch_targets()
    if not targets:
        print(f"{C_BEET_TEXT}No VPN Gate targets fetched.{C_RESET}")
        return

    unique_ips = []
    seen_ips = set()
    for ip, _ in targets:
        if ip not in seen_ips:
            seen_ips.add(ip)
            unique_ips.append(ip)

    print(f"\n{C_CYAN}[1/2] Scanning L2TP/IPsec ({len(unique_ips)} IPs)...{C_RESET}")
    l2tp_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for res in ex.map(probe_l2tp_ip, unique_ips):
            if res is not None:
                l2tp_results.append(res)
    l2tp_results.sort(key=lambda x: x[0])

    l2tp_all_lines = [f"{ip}:{port}  ({ms} ms)" for ms, ip, port in l2tp_results]
    l2tp_top5_lines = [f"{ip}:{port}  ({ms} ms)" for ms, ip, port in l2tp_results[:50]]

    with open(L2TP_ALL_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(l2tp_all_lines) + ("\n" if l2tp_all_lines else ""))
    with open(L2TP_TOP5_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(l2tp_top5_lines) + ("\n" if l2tp_top5_lines else ""))

    print(f"\n{C_CYAN}[2/2] Scanning SSTP/TLS ({len(targets)} IPs)...{C_RESET}")
    sstp_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for res in ex.map(probe_sstp_ip, targets):
            if res is not None:
                sstp_results.append(res)
    sstp_results.sort(key=lambda x: x[0])

    all_lines = [f"{ip}:{port}  ({ms} ms)" for ms, ip, port in sstp_results]
    top5_lines = [f"{ip}:{port}  ({ms} ms)" for ms, ip, port in sstp_results[:50]]

    all_content = "\n".join(all_lines) + ("\n" if all_lines else "")
    top5_content = "\n".join(top5_lines) + ("\n" if top5_lines else "")

    with open(ALL_FILE, "w", encoding="utf-8") as f:
        f.write(all_content)
    with open(LEGACY_ALL, "w", encoding="utf-8") as f:
        f.write(all_content)
    with open(TOP5_FILE, "w", encoding="utf-8") as f:
        f.write(top5_content)

    print(f"\n{C_GREEN}{C_BOLD}✔ L2TP Found: {len(l2tp_results)} | SSTP Found: {len(sstp_results)}{C_RESET}")
    print(f"{C_GREEN}--- Top 5 Fastest SSTP (Test First) ---{C_RESET}")
    for line in top5_lines:
        print(f"  {C_GREEN}• {line}{C_RESET}")
    print(f"{C_DIM}All results saved in: {OUT_DIR}{C_RESET}")


if __name__ == "__main__":
    main()
