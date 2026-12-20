import configparser
import os
import subprocess
import time
from gpiozero import OutputDevice

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.txt")


def load_config(path: str) -> dict:
    """Read key=value settings from a plain text file."""
    parser = configparser.ConfigParser()
    with open(path, "r", encoding="utf-8") as f:
        # Add a virtual section header so the text file doesn't need one
        parser.read_string("[DEFAULT]\n" + f.read())

    cfg = parser["DEFAULT"]
    return {
        "target_IP": cfg["target_IP"].strip(),
        "online_ping_rate": float(cfg["online_ping_rate"]),
        "allowed_ping_delay": float(cfg["allowed_ping_delay"]),  # milliseconds
        "offline_ping_rate": float(cfg["offline_ping_rate"]),
        "BCM_pin": int(cfg["BCM_pin"]),
    }


def is_host_reachable(ip: str, timeout_ms: float) -> bool:
    """Ping the IP once and return True if a reply arrives within timeout_ms."""
    timeout_sec = max(timeout_ms / 1000.0, 0.001)

    try:
        # -c 1: send 1 packet, -W: timeout in seconds
        result = subprocess.run(
            ["ping", "-c", "1", "-W", f"{timeout_sec:.3f}", ip],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=timeout_sec + 1.0,  # safety net for subprocess itself
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        return False


def main():
    config = load_config(CONFIG_FILE)

    target_ip = config["target_IP"]
    online_rate = config["online_ping_rate"]
    allowed_delay = config["allowed_ping_delay"]
    offline_rate = config["offline_ping_rate"]
    bcm_pin = config["BCM_pin"]

    # Initialize GPIO pin as output, starting LOW
    pin = OutputDevice(bcm_pin, initial_value=False)
    is_offline = False

    print(f"Monitoring {target_ip} | GPIO BCM {bcm_pin} (initially LOW)")
    print(f"Rates: online={online_rate}s, offline={offline_rate}s, max delay={allowed_delay}ms")

    try:
        while True:
            if not is_offline:
                # Step 1 & 2: Online state
                time.sleep(online_rate)
                if not is_host_reachable(target_ip, allowed_delay):
                    # Step 3: No response -> set pin HIGH
                    print(f"[{time.strftime('%X')}] {target_ip} offline! Setting BCM {bcm_pin} HIGH.")
                    pin.on()
                    is_offline = True
            else:
                # Step 4: Offline state
                time.sleep(offline_rate)
                if is_host_reachable(target_ip, allowed_delay):
                    # Step 5: Response received -> set pin LOW
                    print(f"[{time.strftime('%X')}] {target_ip} back online! Setting BCM {bcm_pin} LOW.")
                    pin.off()
                    is_offline = False

    except KeyboardInterrupt:
        print("\nStopping monitor...")
    finally:
        pin.off()
        pin.close()


if __name__ == "__main__":
    main()