# Daemon Mode - Continuous Operation

คู่มือการรัน bot แบบต่อเนื่อง 24/7 พร้อม watchdog และป้องกัน memory leak

## 🎯 Features

- ✅ **Auto-restart** - รีสตาร์ทอัตโนมัติเมื่อเกิดปัญหา
- ✅ **Memory monitoring** - ตรวจสอบ memory leak
- ✅ **Health checks** - ตรวจสุขภาพระบบอัตโนมัติ
- ✅ **Watchdog file** - ไฟล์สำหรับ monitor ภายนอก
- ✅ **Graceful shutdown** - ปิดระบบอย่างปลอดภัย
- ✅ **Resource limits** - จำกัดการใช้ทรัพยากร

## 🚀 Quick Start

### รันแบบ Daemon

```bash
# รัน daemon mode
python cli.py daemon

# หรือใช้ bot_daemon.py โดยตรง
python bot_daemon.py
```

### ตรวจสอบสถานะ

```bash
# ดู watchdog status
python cli.py watchdog

# ดูสถานะ bot
python cli.py status

# ดู logs
tail -f logs/trading_bot.log
```

## ⚙️ Configuration

แก้ไข `.env`:

```bash
# Watchdog Settings
MAX_MEMORY_MB=500                    # Max memory ก่อน restart (MB)
MAX_CONSECUTIVE_FAILURES=5           # Max failures ติดต่อกันก่อน restart
MAX_RUN_TIME_HOURS=168              # Max uptime ก่อน restart (1 สัปดาห์)

# Daemon Settings
RUN_INTERVAL_SECONDS=3600           # รันทุก 1 ชั่วโมง
```

## 🖥️ VPS Deployment

### Option 1: Systemd Service (แนะนำ)

```bash
# ติดตั้ง daemon service
sudo cp deploy/trading-bot-daemon.service /etc/systemd/system/
sudo sed -i "s/YOUR_USERNAME/$USER/g" /etc/systemd/system/trading-bot-daemon.service

# Enable และ start
sudo systemctl daemon-reload
sudo systemctl enable trading-bot-daemon
sudo systemctl start trading-bot-daemon

# ตรวจสอบสถานะ
sudo systemctl status trading-bot-daemon

# ดู logs
sudo journalctl -u trading-bot-daemon -f
```

### Option 2: Screen/Tmux

```bash
# ใช้ screen
screen -S trading-bot
python bot_daemon.py
# กด Ctrl+A, D เพื่อ detach

# กลับมาดู
screen -r trading-bot

# หรือใช้ tmux
tmux new -s trading-bot
python bot_daemon.py
# กด Ctrl+B, D เพื่อ detach

# กลับมาดู
tmux attach -t trading-bot
```

## 📊 Monitoring

### Internal Monitoring

Bot มี watchdog ภายในที่ตรวจสอบ:

1. **Memory Usage** - ใช้ memory เกินไหม
2. **Uptime** - รันนานเกินไปไหม
3. **Failure Rate** - ล้มเหลวบ่อยไหม
4. **Stale Runs** - ไม่มี successful run นานเกินไปไหม

### External Monitoring

```bash
# รัน external monitor
python monitor.py

# หรือใช้ CLI
python cli.py monitor
```

Monitor จะตรวจสอบ watchdog file ทุก 5 นาที

### Watchdog File

Bot สร้างไฟล์ `data/watchdog.txt` ที่มีข้อมูล:
- Timestamp ล่าสุด
- Status (running/waiting/stopped)
- Process ID

## 🛡️ Memory Leak Prevention

### Automatic Cleanup

Bot ทำ cleanup อัตโนมัติ:

```python
# หลังทุก run
- Force garbage collection
- Clear caches
- Close unused connections
- Limit object retention
```

### Memory Monitoring

```bash
# ดู memory usage ใน logs
grep "memory_mb" logs/trading_bot.log

# ดู memory trend
grep "Memory usage" logs/trading_bot.log
```

### Manual Cleanup

```bash
# Restart bot ถ้า memory สูง
sudo systemctl restart trading-bot-daemon
```

## 🔄 Auto-Restart Conditions

Bot จะ restart อัตโนมัติเมื่อ:

1. **Memory > MAX_MEMORY_MB** (default: 500 MB)
2. **Uptime > MAX_RUN_TIME_HOURS** (default: 168 hours = 1 week)
3. **Consecutive failures > MAX_CONSECUTIVE_FAILURES** (default: 5)
4. **No successful run > 24 hours**

## 📝 Example Logs

### Normal Operation

```
2024-01-15 09:00:00 | INFO | bot_daemon | Starting Trading Bot Daemon
2024-01-15 09:00:01 | INFO | bot_daemon | Daemon started successfully | run_interval=3600
2024-01-15 09:00:02 | INFO | bot | Starting bot execution cycle
2024-01-15 09:05:30 | INFO | bot | Bot execution completed successfully
2024-01-15 09:05:31 | INFO | watchdog | Health check passed | memory_mb=245.3 | uptime_hours=12.5
2024-01-15 09:05:32 | INFO | bot_daemon | Waiting 3600 seconds until next run
```

### Memory Warning

```
2024-01-15 15:30:00 | WARNING | watchdog | Memory usage increasing trend detected | current=480.5 | average=420.3
2024-01-15 15:30:01 | INFO | memory | Garbage collection freed 1523 objects
```

### Auto-Restart

```
2024-01-22 09:00:00 | WARNING | watchdog | Restart required: Maximum uptime reached
2024-01-22 09:00:01 | INFO | bot_daemon | Shutting down daemon gracefully
2024-01-22 09:00:02 | INFO | bot_daemon | Daemon stopped
```

## 🔧 Troubleshooting

### Bot ไม่ restart อัตโนมัติ

```bash
# ตรวจสอบ systemd service
sudo systemctl status trading-bot-daemon

# ดู logs
sudo journalctl -u trading-bot-daemon -n 100

# Restart manually
sudo systemctl restart trading-bot-daemon
```

### Memory leak ยังเกิด

```bash
# ลด MAX_RUN_TIME_HOURS ใน .env
MAX_RUN_TIME_HOURS=24  # Restart ทุก 24 ชั่วโมง

# ลด RUN_INTERVAL_SECONDS
RUN_INTERVAL_SECONDS=1800  # รันทุก 30 นาที

# Restart service
sudo systemctl restart trading-bot-daemon
```

### Watchdog stale

```bash
# ตรวจสอบ watchdog file
cat data/watchdog.txt

# ตรวจสอบว่า bot ยังรันอยู่ไหม
ps aux | grep bot_daemon

# ถ้าไม่รัน, start ใหม่
python bot_daemon.py
```

## 📈 Performance Tips

### 1. Optimize Run Interval

```bash
# สำหรับ day trading
RUN_INTERVAL_SECONDS=300  # ทุก 5 นาที

# สำหรับ swing trading
RUN_INTERVAL_SECONDS=3600  # ทุก 1 ชั่วโมง

# สำหรับ position trading
RUN_INTERVAL_SECONDS=14400  # ทุก 4 ชั่วโมง
```

### 2. Memory Limits

```bash
# VPS ขนาดเล็ก (1GB RAM)
MAX_MEMORY_MB=300

# VPS ขนาดกลาง (2GB RAM)
MAX_MEMORY_MB=500

# VPS ขนาดใหญ่ (4GB+ RAM)
MAX_MEMORY_MB=1000
```

### 3. Restart Schedule

```bash
# Restart ทุกวัน
MAX_RUN_TIME_HOURS=24

# Restart ทุกสัปดาห์
MAX_RUN_TIME_HOURS=168

# Restart ทุกเดือน
MAX_RUN_TIME_HOURS=720
```

## 🆘 Emergency Stop

```bash
# Stop daemon
sudo systemctl stop trading-bot-daemon

# หรือถ้ารันด้วย screen/tmux
screen -r trading-bot
# กด Ctrl+C

# Remove lock file
rm data/bot.lock

# Close all positions ผ่าน Alpaca dashboard
```

## 📊 Health Check Script

สร้าง cron job สำหรับตรวจสอบ:

```bash
# เพิ่มใน crontab
crontab -e

# ตรวจสอบทุก 10 นาที
*/10 * * * * cd /opt/trading-bot && /opt/trading-bot/venv/bin/python cli.py watchdog >> /opt/trading-bot/logs/health_check.log 2>&1
```

## 🎯 Best Practices

1. **Monitor Regularly** - ตรวจสอบ logs อย่างน้อยวันละครั้ง
2. **Set Alerts** - ตั้ง email/SMS alerts สำหรับ errors
3. **Backup Database** - Backup `data/trading_bot.db` ทุกวัน
4. **Test Restart** - ทดสอบ restart mechanism เป็นประจำ
5. **Update Regularly** - อัพเดท code และ dependencies
6. **Resource Monitoring** - ติดตาม CPU, Memory, Disk usage

---

**Bot พร้อมรันต่อเนื่องหลายสัปดาห์โดยไม่ต้อง restart ด้วยตัวเอง!** 🚀
