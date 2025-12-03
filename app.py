import asyncio
import sqlite3
from datetime import datetime
from bleak import BleakScanner, BleakClient
from switchbot.devices.smart_thermostat_radiator import SwitchbotSmartThermostatRadiator

async def get_thermostat_reading(mac, key_id, encryption_key, max_retries=4):
    for attempt in range(max_retries):
        try:
            device = await BleakScanner.find_device_by_address(mac, timeout=5.0)

            if not device:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    print(f"  ⚠️ Device not found, retry {attempt + 1}/{max_retries} in {wait_time}s")
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    print(f"  ✗ Device {mac} not found after {max_retries} attempts")
                    return None

            thermostat = SwitchbotSmartThermostatRadiator(
                device=device,
                key_id=key_id,
                encryption_key=encryption_key
            )

            async with asyncio.timeout(10):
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

        except asyncio.TimeoutError:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                print(f"  ⚠️ Retry {attempt + 1}/{max_retries} in {wait_time}s: Timeout")
                await asyncio.sleep(wait_time)
            else:
                print(f"  ✗ Failed after {max_retries} attempts: Connection timeout")
                return None
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                print(f"  ⚠️ Retry {attempt + 1}/{max_retries} in {wait_time}s: {e}")
                await asyncio.sleep(wait_time)
            else:
                print(f"  ✗ Failed after {max_retries} attempts: {e}")
                return None

async def process_device(device_id, room_name, mac, key_id, encryption_key, conn, semaphore):
    async with semaphore:
        print(f"Processing {room_name}...")

        reading = await get_thermostat_reading(mac, key_id, encryption_key)

        if reading:
            cursor = conn.cursor()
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

    semaphore = asyncio.Semaphore(1)

    tasks = [
        process_device(device_id, room_name, mac, key_id, encryption_key, conn, semaphore)
        for device_id, room_name, mac, key_id, encryption_key in devices
    ]
    await asyncio.gather(*tasks)

    conn.close()
    print("Done!")


if __name__ == "__main__":
    asyncio.run(main())