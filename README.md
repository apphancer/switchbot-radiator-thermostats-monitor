# SwitchBot Radiator Thermostats Monitor

Monitor and log temperature data from [SwitchBot Smart Radiator Thermostats](https://eu.switch-bot.com/de/collections/smart-thermostats) via Bluetooth on a Raspberry Pi, storing readings in SQLite locally.

Built with the [pySwitchbot](https://github.com/sblibs/pySwitchbot) library.
Can be run standalone as a Python script or integrated as an automation within Home Assistant OS.

## Standalone Installation

### Step 1: System Preparation

#### 1.1 Update System and install uv

```shell
sudo apt-get update
sudo apt-get upgrade
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Follow instructions from uv install, or restart terminal.

#### 1.2 Install Dependencies

Clone the project repo and cd into the project directory. Then run:

```shell
sudo apt-get install libffi-dev
uv sync
```

### Step 2: Get Thermostat Details

#### 2.1 Find device MAC Address

1. Open SwitchBot mobile app
2. Navigate to the Smart Thermostat
3. Tap settings
4. Find device information
5. Note the BLE MAC Address (e.g., A0:XX:XX:XX:XX:XX)

#### 2.2 Get Encryption Keys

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

When prompted, enter SwitchBot account password.
Save these output values - they will be needed for the next step.

Populate the database with the values.

The cloned repo can be deleted if needed.

``` shell
rm -rf pySwitchbot
```

### Step 3: Run the script

Make sure Bluetooth is enabled and MAC address for the device can be found. E.g. run

```shell
bluetoothctl
scan on
```

The script can be run manually:

```shell
uv run python app.py
```

Or schedule with cron to run every with the desired frequency:

`crontab -e`

Example cron task:

```shell
1,16,31,46 * * * * cd /home/pi/thermostats && /home/pi/.local/bin/uv run python app.py >> /home/pi/thermostats/cron.log 2>&1
```

## Home Assistant OS Installation


### Step 1: Update System and install uv

```shell
curl -LsSf https://astral.sh/uv/install.sh | sh
```

uv should get installed under /root/.local/bin but it's not accessible under Home Assistant, for this reason, create a symlink:

```shell
ln -s /root/.local/bin/uv /usr/local/bin/uv
```

Clone the project repo inside `/config/custom-scripts` and cd into the project directory. Then run:

```shell
uv sync
```

### Step 2: Get Thermostat Details

If needed, follow instructions under Standalone Installation > Step 2: Get Thermostat Details

### Step 3: Configure Home Assistant 

Edit `configuration.yaml` and add

```yaml
shell_command:
  switchbot_thermostats_monitor: cd /config/custom-scripts/thermostats && uv run app.py >> /config/custom-scripts/thermostats/cron.log 2>&1
```

Create a new automation with triggers as needed. 

Example:

```yaml
alias: Switchbot Thermostats Logger
description: ""
triggers:
  - trigger: time_pattern
    minutes: "1"
  - trigger: time_pattern
    minutes: "16"
  - trigger: time_pattern
    minutes: "31"
  - trigger: time_pattern
    minutes: "46"
actions:
  - action: shell_command.switchbot_thermostats_monitor
    metadata: {}
    data: {}
```