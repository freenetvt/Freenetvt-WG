import concurrent.futures
import csv
import io
import os
import socket
import ssl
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
WORKERS = 30
L2TP_PORTS = (1701, 500, 4500)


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
    # ISAKMP / NAT-T / L2TP UDP probe
    ike_packet = b"\x00" * 8 + b"\x01\x10\x02\x00" + b"\x00" * 16
    for port in L2TP_PORTS:
        start = time.perf_counter()
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.settimeout(TIMEOUT)
                sock.sendto(ike_packet if port in (500, 4500) else b"\xff\x02\x00\x0a\x00\x00\x00\x00\x00\x00", (ip, port))
                sock.recvfrom(256)
                ms = int((time.perf_counter() - start) * 1000)
                return (ms, ip, port)
        except Exception:
            continue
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
                return (ms, ip, port)
    except Exception:
        return None


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=== Freenetvt L2TP + SSTP IP Scanner ===")
    print("Fetching VPN Gate list...")
    targets = fetch_targets()
    if not targets:
        print("No VPN Gate targets fetched.")
        return

    unique_ips = []
    seen_ips = set()
    for ip, _ in targets:
        if ip not in seen_ips:
            seen_ips.add(ip)
            unique_ips.append(ip)

    print(f"[1/2] Probing L2TP/IPsec ({len(unique_ips)} unique IPs on UDP 1701/500/4500)...")
    l2tp_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for res in ex.map(probe_l2tp_ip, unique_ips):
            if res is not None:
                l2tp_results.append(res)
    l2tp_results.sort(key=lambda x: x[0])

    l2tp_all_lines = [f"{ip}:{port}  ({ms} ms)" for ms, ip, port in l2tp_results]
    l2tp_top5_lines = [f"{ip}:{port}  ({ms} ms)" for ms, ip, port in l2tp_results[:5]]

    with open(L2TP_ALL_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(l2tp_all_lines) + ("\n" if l2tp_all_lines else ""))
    with open(L2TP_TOP5_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(l2tp_top5_lines) + ("\n" if l2tp_top5_lines else ""))

    print(f"L2TP responsive IPs saved: {len(l2tp_results)}")
    for line in l2tp_top5_lines:
        print("  [L2TP]", line)

    print(f"\n[2/2] Probing SSTP/TLS ({len(targets)} targets)...")
    sstp_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for res in ex.map(probe_sstp_ip, targets):
            if res is not None:
                sstp_results.append(res)
    sstp_results.sort(key=lambda x: x[0])

    all_lines = [f"{ip}:{port}  ({ms} ms)" for ms, ip, port in sstp_results]
    top5_lines = [f"{ip}:{port}  ({ms} ms)" for ms, ip, port in sstp_results[:5]]

    all_content = "\n".join(all_lines) + ("\n" if all_lines else "")
    top5_content = "\n".join(top5_lines) + ("\n" if top5_lines else "")

    with open(ALL_FILE, "w", encoding="utf-8") as f:
        f.write(all_content)
    with open(LEGACY_ALL, "w", encoding="utf-8") as f:
        f.write(all_content)
    with open(TOP5_FILE, "w", encoding="utf-8") as f:
        f.write(top5_content)

    print(f"Total SSTP responsive IPs saved: {len(sstp_results)}")
    print("--- Top 5 fastest SSTP (test these first) ---")
    for line in top5_lines:
        print(" ", line)
    print(f"L2TP all file: {L2TP_ALL_FILE}")
    print(f"SSTP all file: {ALL_FILE}")
    print(f"SSTP top5 file:{TOP5_FILE}")


if __name__ == "__main__":
    main()
