import asyncio
import sqlite3
from datetime import datetime
from bleak import BleakScanner, BleakClient
from switchbot.devices.smart_thermostat_radiator import SwitchbotSmartThermostatRadiator

async def get_thermostat_reading(mac, key_id, encryption_key):
    """Get thermostat reading and return as dict"""
    try:
        device = await BleakScanner.find_device_by_address(mac)

        if not device:
            print(f"  ✗ Device {mac} not found!")
            return None

        thermostat = SwitchbotSmartThermostatRadiator(
            device=device,
            key_id=key_id,
            encryption_key=encryption_key
        )

        async with BleakClient(device) as client:
            if not client.is_connected:
                print(f"  ✗ Failed to connect")
                return None

            info = await thermostat.get_basic_info()

            if not info:
                print(f"  ✗ Failed to get info")
                return None

            print(f"  ✓ Got reading: {info['temperature']}°C")

            return {
                'mode': info['mode'],
                'temperature_requested': info['target_temp'],
                'temperature_read': info['temperature']
            }

    except Exception as e:
        print(f"  ✗ Error: {e}")
        return None


async def main():
    conn = sqlite3.connect('data.db')
    cursor = conn.cursor()

    cursor.execute('SELECT id, room_name, mac, switchbot_key_id, switchbot_encryption_key FROM device')
    devices = cursor.fetchall()

    if not devices:
        print("No devices found in database")
        conn.close()
        return

    print(f"Found {len(devices)} devices\n")

    for device_id, room_name, mac, key_id, encryption_key in devices:
        print(f"Processing {room_name}...")

        reading = await get_thermostat_reading(mac, key_id, encryption_key)

        if reading:
            cursor.execute(
                '''INSERT INTO log
                   (device_id, mode, temperature_requested, temperature_read, created_at) 
                   VALUES (?, ?, ?, ?, ?)''',
                (
                    device_id,
                    reading['mode'],
                    reading['temperature_requested'],
                    reading['temperature_read'],
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                )
            )
            conn.commit()
            print(f"  ✅ Recorded reading\n")
        else:
            print(f"  ⚠️ Skipped recording\n")

    conn.close()
    print("Done!")


if __name__ == "__main__":
    asyncio.run(main())
