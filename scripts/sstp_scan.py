import csv
import io
import os
import socket
import ssl
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

VPNGATE_CSV_URLS = [
    "https://www.vpngate.net/api/iphone/",
    "http://www.vpngate.net/api/iphone/",
]
TOP_SERVERS = 5
TIMEOUT = 2.0
WORKERS = 40
BASE_DIR = "/data/data/com.termux/files/home/Freenetvt-WG"
SSTP_OUT_DIR = os.path.join(BASE_DIR, "sstp_output")

def fetch_vpngate_sstp_targets():
    raw_text = None
    for url in VPNGATE_CSV_URLS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                raw_text = resp.read().decode("utf-8", errors="ignore")
            if raw_text and "," in raw_text:
                break
        except Exception:
            continue

    if not raw_text:
        return []

    lines = [ln for ln in raw_text.splitlines() if ln and not ln.startswith("*") and not ln.startswith("#")]
    if not lines:
        return []

    reader = csv.reader(io.StringIO("\n".join(lines)))
    header = next(reader, None)
    if not header:
        return []

    targets = []
    for row in reader:
        if len(row) < 15:
            continue
        host = row[0].strip()
        ip = row[1].strip()
        country = row[5].strip()
        if ip:
            targets.append({
                "ip": ip,
                "host": host,
                "port": 443,
                "country": country,
            })
    return targets

def probe_sstp_tls(item):
    ip = item["ip"]
    port = item["port"]
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    start = time.perf_counter()
    try:
        with socket.create_connection((ip, port), timeout=TIMEOUT) as sock:
            sock.settimeout(TIMEOUT)
            with ctx.wrap_socket(sock, server_hostname=(host or ip)) as ssock:
                req = (
                    f"SSTP_DUPLEX_POST /sra_{{BA195980-CD49-458b-9E23-C84EE01CD75B}}/ HTTP/1.1\r\n"
                    f"Host: {host or ip}\r\n"
                    f"Content-Length: 0\r\n\r\n"
                ).encode("utf-8")
                ssock.sendall(req)
                data = ssock.recv(256)
                ms = int((time.perf_counter() - start) * 1000)
                return (ms, item, True)
    except Exception:
        return None

def main():
    os.makedirs(SSTP_OUT_DIR, exist_ok=True)
    print("=== Freenetvt Independent SSTP Scanner ===")
    print("Fetching public VPN Gate server list...")
    targets = fetch_vpngate_sstp_targets()
    if not targets:
        print("Could not fetch VPN Gate list. Check network or DNS.")
        return

    print(f"Found {len(targets)} candidate servers. Testing SSTP/TLS...\n")
    results = []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(probe_sstp_tls, t) for t in targets]
        for fut in as_completed(futures):
            res = fut.result()
            if res:
                ms, item, sstp_hint = res
                results.append((ms, item, sstp_hint))
                tag = "SSTP-OK" if sstp_hint else "TLS-OK"
                print(f"[{tag}] {item['ip']}:{item['port']} ({item['country']}) -> {ms} ms")

    results.sort(key=lambda x: x[0])
    if not results:
        print("\nNo responsive SSTP servers found on this network.")
        return

    top = results[:TOP_SERVERS]
    top_path = os.path.join(SSTP_OUT_DIR, "sstp_top5.txt")
    all_path = os.path.join(SSTP_OUT_DIR, "sstp_all.txt")

    with open(top_path, "w", encoding="utf-8") as f:
        for ms, item, _ in top:
            f.write(f"{item['ip']}:{item['port']}  # {item['country']} | {ms}ms\n")

    with open(all_path, "w", encoding="utf-8") as f:
        for ms, item, _ in results:
            f.write(f"{item['ip']}:{item['port']}  # {item['country']} | {ms}ms\n")

    print(f"\nSaved {len(results)} active servers to {all_path}")
    print(f"Top {len(top)} fastest SSTP servers saved to {top_path}:")
    for i, (ms, item, _) in enumerate(top, 1):
        print(f"  {i}. {item['ip']}:{item['port']} ({item['country']}) - {ms} ms")
    print("\nUse option [6] in menu to copy ONLY SSTP results to Downloads.")

if __name__ == "__main__":
    main()
