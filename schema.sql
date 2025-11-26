CREATE TABLE device (id INTEGER PRIMARY KEY AUTOINCREMENT, room_name VARCHAR, mac VARCHAR(17), switchbot_key_id VARCHAR(2), switchbot_encryption_key VARCHAR);
CREATE TABLE log (id INTEGER PRIMARY KEY AUTOINCREMENT, device_id INTEGER, mode VARCHAR, temperature_requested REAL, temperature_read REAL, created_at DATETIME);
