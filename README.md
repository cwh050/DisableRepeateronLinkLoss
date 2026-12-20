# Installation Instructions

## Part 1: Prepare the microSD Card on a desktop computer

Download and install Raspberry Pi Imager on your computer.

Insert a microSD card into the computer and open Raspberry Pi Imager.

Choose your settings:
- Device: Raspberry Pi 4
- Operating System: Raspberry Pi OS (other) → Raspberry Pi OS Lite (64-bit)
- Storage: Select your microSD card.

Click Next and choose Edit Settings (OS Customization):
- Hostname: e.g., Site1 (lets you connect via site1.local instead of hunting for an IP address. If your network supports DNS!).
- Username and Password: Create your account (the steps below assume pi, so adjust if you pick something else).
- Services tab: Check Enable SSH and select Use password authentication.

Save the settings and click Yes to flash the card.

## Part 2: Boot and Connect Over Ethernet

Insert the flashed microSD card into the Raspberry Pi 4.

Plug an Ethernet cable from your router or switch into the Pi.

Plug in the USB-C power supply. Wait 60–90 seconds for the first boot to finish.

Open a terminal on your computer (Command Prompt/PowerShell on Windows, Terminal on Mac/Linux) and connect:

`ssh pi@x.x.x.x`    (replace x.x.x.x with the Raspberry Pi's IP address or hostname).

Type yes when asked about the host fingerprint, then enter your password.

## Part 3: Set Up the Project Files

Update the system and ensure gpiozero is installed:

`sudo apt update && sudo apt install -y python3-gpiozero nano`

Create a dedicated folder and move into it:

`mkdir -p /home/pi/ping_monitor`

`cd /home/pi/ping_monitor`

Create config.txt:
`nano config.txt`
Paste in the following settings, then press Ctrl+O, Enter, Ctrl+X to save and exit:

`target_IP=8.8.8.8`

`online_ping_rate=10` 

`allowed_ping_delay=500`

`offline_ping_rate=2`

`BCM_pin=17`

You can also download and copy the config.txt file located in this repository.

Download and copy the ping_monitor.py file to /home/pi/ping_monitor:

`scp path/to/ping_monitor.py pi@pingmon.local:/home/pi/ping_monitor/`

Replace **path/to/ping_monitor.py** with the actual path on your PC (e.g. C:\Users\DJ0WH\Downloads\ping_monitor.py).

## Part 4: Test the Script Manually

Run the script once to confirm it works before turning it into a background service:

`python3 ping_monitor.py`

You should see:

*Monitoring 8.8.8.8 | GPIO BCM 17 (initially LOW)*

Press Ctrl+C to stop the manual test.

## Part 5: Enable Auto-Start on Boot (systemd)

Create the service file:

`sudo nano /etc/systemd/system/ping-monitor.service`

Paste the configuration below (change pi if you chose a different username):

`[Unit]`

`Description=Ping Monitor GPIO Service`

`After=network-online.target`

`Wants=network-online.target`


`[Service]`

`Type=simple`

`User=pi`

`Group=pi`

`WorkingDirectory=/home/pi/ping_monitor`

`ExecStart=/usr/bin/python3 -u /home/pi/ping_monitor/ping_monitor.py`

`Restart=always`

`RestartSec=5`


`[Install]`

`WantedBy=multi-user.target`

Save and exit (Ctrl+O, Enter, Ctrl+X).

Reload, enable, and start the service:

`sudo systemctl daemon-reload`

`sudo systemctl enable ping-monitor.service`

`sudo systemctl start ping-monitor.service`

Confirm it is running without errors:

`sudo systemctl status ping-monitor.service`

If you see a GPIO permission error, run `sudo usermod -aG gpio pi` and reboot with `sudo reboot`.

## Part 6: Wire External Hardware to BCM 17 or whichever GPIO you choose. 

Before connecting any wires, shut down the Pi and unplug power:

`sudo shutdown -h now`

> A BCM pin outputs 3.3 V when HIGH and 0 V when LOW. Never connect 5 V or higher directly back into a Pi GPIO pin. A single pin can safely supply only about 16 mA. You can drive a small LED (with a resistor) or a signal input on a relay module/MOSFET—never power a motor, solenoid, or heavy relay coil directly from the pin.

Holding the Pi with the USB/Ethernet ports at the bottom and the 40-pin header along the right edge (top-left of the header is Pin 1):

- Physical Pin 11 = BCM 17 (your signal output pin)
- Physical Pin 9 (right above Pin 11) or Pin 6 = GND (Ground)

## Part 7: Power Up and Verify End-to-End

Plug the USB-C power back in. The service will start automatically once Ethernet connects.

SSH back in and watch the live log:

`journalctl -u ping-monitor.service -f`

Simulate an outage by disconnecting the IP link and wait 'online_ping' seconds.

You should see the log print offline! Setting BCM 17 HIGH. The repeater will reboot and become disabled.

Reconnect the IP link and wait 'online_ping' seconds. The repeater will reboot and become enabled once more.
