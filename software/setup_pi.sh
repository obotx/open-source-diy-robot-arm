#!/bin/bash
# Prepares a Raspberry Pi (Zero 2 W, 3, 4 or 5 with Raspberry Pi OS Bookworm or newer) for the arm:
# installs Klipper, puts its firmware on the SKR Pico and starts the control page at every boot.
# Connect the Pi to the internet and to the motor board (USB), switch the 24 V supply on, then run:  bash setup_pi.sh
# It can be run again at any time. Your own changes in ~/stripe_arm.cfg are kept.
set -e
cd "$(dirname "$0")"
HERE=$PWD
KLIPPER=$HOME/klipper
VERSION=v0.14.0                 # the control program is tested with this version
CFG=$HOME/stripe_arm.cfg

echo '== 1. Packages'
sudo apt-get update
sudo apt-get install -y git build-essential python3-dev python3-venv libffi-dev gcc-arm-none-eabi libnewlib-arm-none-eabi libstdc++-arm-none-eabi-newlib

echo '== 2. Klipper'
[ -d "$KLIPPER" ] || git clone --depth 1 --branch $VERSION https://github.com/Klipper3d/klipper "$KLIPPER"
[ -d "$HOME/klippy-env" ] || python3 -m venv "$HOME/klippy-env"
"$HOME/klippy-env/bin/pip" install -q -r "$KLIPPER/scripts/klippy-requirements.txt"
ln -sf "$HERE/klipper/stripe_arm.py" "$KLIPPER/klippy/extras/stripe_arm.py"

board() { ls /dev/serial/by-id/usb-Klipper_rp2040_* 2>/dev/null | head -1; }
if [ -z "$(board)" ]; then
    echo '== 3. Firmware for the motor board'
    printf 'CONFIG_LOW_LEVEL_OPTIONS=y\nCONFIG_MACH_RPXXXX=y\nCONFIG_MACH_RP2040=y\nCONFIG_RPXXXX_USB=y\n' > "$KLIPPER/.config"
    make -C "$KLIPPER" olddefconfig
    make -C "$KLIPPER" -j2
    DISK=/dev/disk/by-label/RPI-RP2
    if [ ! -e $DISK ]; then
        echo
        echo 'Now put a jumper on the two BOOT pins of the SKR Pico and press its RESET button.'
        echo 'Waiting for the board ...'
        while [ ! -e $DISK ]; do sleep 1; done
    fi
    MNT=$(mktemp -d)
    sudo mount $DISK "$MNT"
    sudo cp "$KLIPPER/out/klipper.uf2" "$MNT/"
    sync
    sudo umount "$MNT" 2>/dev/null || true
    rmdir "$MNT" 2>/dev/null || true
    echo 'Done. Take the BOOT jumper off again and press RESET.'
    while [ -z "$(board)" ]; do sleep 1; done
fi

echo '== 4. Configuration'
[ -f "$CFG" ] || cp klipper/printer.cfg "$CFG"
sed -i "s|^serial:.*|serial: $(board)|" "$CFG"
echo "Motor board: $(board)"
echo "Settings of the motors: $CFG"

echo '== 5. Start at every boot'
sudo tee /etc/systemd/system/arm-klipper.service >/dev/null <<UNIT
[Unit]
Description=Klipper for the robot arm
After=network.target
[Service]
User=$USER
ExecStart=$HOME/klippy-env/bin/python $KLIPPER/klippy/klippy.py $CFG -l /tmp/klippy.log -a /tmp/klippy_uds
Restart=always
RestartSec=5
Nice=-10
[Install]
WantedBy=multi-user.target
UNIT
sudo tee /etc/systemd/system/arm-page.service >/dev/null <<UNIT
[Unit]
Description=Control page of the robot arm
After=arm-klipper.service
[Service]
User=$USER
WorkingDirectory=$HERE
ExecStart=/usr/bin/python3 $HERE/main.py
Restart=on-failure
RestartSec=3
[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable --now arm-klipper.service arm-page.service
sudo systemctl restart arm-klipper.service arm-page.service
echo
echo "Ready. Control page: http://$(hostname).local:8080"
echo 'Go on with the chapter "First start" before you press Home.'
