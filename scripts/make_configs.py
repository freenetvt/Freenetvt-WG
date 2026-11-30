import base64
import os
import socket
import urllib.parse


def load_endpoints(path="targets.txt"):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def check_endpoint(ep, timeout=1.5):
    if ":" not in ep:
        return False
    host, port_str = ep.rsplit(":", 1)
    try:
        port = int(port_str)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(timeout)
            s.sendto(b"\x00", (host, port))
        return True
    except Exception:
        return False


def main():
    endpoints = load_endpoints("targets.txt")
    if not endpoints:
        print("No endpoints found in targets.txt", flush=True)
        return

    priv_key = urllib.parse.quote(base64.b64encode(os.urandom(32)).decode(), safe="")
    pub_key = urllib.parse.quote("bmXOC+1JFxEMF9dyiK2H5/1SUtzH0JuVo51h2wPfgyo=", safe="")

    configs = []
    total = len(endpoints)
    for idx, ep in enumerate(endpoints, start=1):
        print(f"[{idx}/{total}] Testing {ep} ...", end=" ", flush=True)
        if not check_endpoint(ep):
            print("SKIP", flush=True)
            continue
        print("OK", flush=True)
        tag = urllib.parse.quote(f"Freenetvt #{idx} - {ep}", safe="")
        uri = (
            f"wireguard://{priv_key}@{ep}"
            f"?address=172.16.0.2/32&mtu=1280&publickey={pub_key}#{tag}"
        )
        configs.append(uri)

    with open("working_configs.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(configs) + ("\n" if configs else ""))

    print(f"Saved {len(configs)} configs to working_configs.txt", flush=True)


if __name__ == "__main__":
    main()
