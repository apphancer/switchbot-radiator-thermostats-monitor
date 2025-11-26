import asyncio
from bleak import BleakScanner, BleakClient
from switchbot.devices.smart_thermostat_radiator import SwitchbotSmartThermostatRadiator

async def main():
    THERMOSTAT_MAC = ""
    KEY_ID = ""
    ENCRYPTION_KEY = ""

    try:
        print("Scanning for device...")
        device = await BleakScanner.find_device_by_address(THERMOSTAT_MAC)

        if not device:
            print(f"Device {THERMOSTAT_MAC} not found!")
            return

        print(f"✓ Found device: {device.name}")


        thermostat = SwitchbotSmartThermostatRadiator(
            device=device,
            key_id=KEY_ID,
            encryption_key=ENCRYPTION_KEY
        )

        print("Connecting...")
        async with BleakClient(device) as client:
            print(f"✓ Connected: {client.is_connected}")

            info = await thermostat.get_basic_info()

            print(f"\n=== Thermostat Status ===")
            print(f"Current Temperature: {info['temperature']}°C")
            print(f"Target Temperature: {info['target_temp']}°C")
            print(f"Mode: {info['mode']}")
            print(f"Battery: {info['battery']}%")
            print(f"Door Open: {info['door_open']}")
            print(f"Child Lock: {info['child_lock']}")

        print("✓ Disconnected")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())