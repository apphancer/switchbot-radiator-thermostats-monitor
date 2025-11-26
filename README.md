# SwitchBot Radiator Thermostats

## Overview

This guide walks through setting up pySwitchbot on a Raspberry Pi 3B to connect to and control a SwitchBot Smart Thermostat Radiator via Bluetooth.
This uses the [pySwitchbot](https://github.com/sblibs/pySwitchbot) library.

## Step 1: System Preparation

### 1.1 Update System and install uv

```shell
sudo apt-get update
sudo apt-get upgrade
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Follow instructions from uv install, or restart terminal.

### 1.2 Install Dependencies

```shell
sudo apt-get install libbluetooth-dev libboost-python-dev git python3-pip
sudo apt-get install libffi-dev
```

## Step 2: Get Thermostat Details

### 2.1 Find MAC Address

1. Open SwitchBot mobile app
2. Navigate to your Smart Thermostat
3. Tap settings (gear icon)
4. Tap the three dots (⋮) menu
5. Note the BLE MAC Address (e.g., ⁠A0:XX:XX:XX:XX:XX)

### 2.2 Get Encryption Keys

Clone the pySwitchbot repository:

```shell
cd ~
git clone https://github.com/sblibs/pySwitchbot.git
cd pySwitchbot/scripts
```

Run the encryption key retrieval script:

```shell
uv run python pySwitchbot/scripts/get_encryption_key.py DEVICE_MAC_ADDRESS SWITCHBOT_USERNAME
```

When prompted, enter your SwitchBot account password.
Save these output values — they will be needed for the next step.

The cloned repo can be deleted if needed.

``` shell
rm -rf pySwitchbot
```

## Step 3: Install Dependencies

```shell
uv sync
```

### Step 4: Run the script

Make sure Bluetooth is enabled and MAC address for the device can be found. E.g. run

```shell
bluetoothctl
scan on
```

Now the script can run:

```shell
uv run python app.py
```

To run with a cron:

`crontab -e`

```shell
1,16,31,46 * * * * cd /home/pi/thermostats && /home/pi/.local/bin/uv run python app.py >> /home/pi/thermostats/cron.log 2>&1
```