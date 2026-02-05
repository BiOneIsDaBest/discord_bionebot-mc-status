# 🤖 Minecraft Discord Bot

Bot Discord tự động giám sát và quản lý Minecraft server với giao diện trực quan.

![Status](https://img.shields.io/badge/status-active-success)
![Python](https://img.shields.io/badge/python-3.8+-blue)
![Discord.py](https://img.shields.io/badge/discord.py-2.3+-purple)

## ✨ Tính năng

### 📊 Giám sát Server
- ✅ Tự động kiểm tra trạng thái server mỗi 5 phút
- ✅ Hiển thị số người chơi online/max
- ✅ Hiển thị ping và phiên bản server
- ✅ Danh sách người chơi đang online (tối đa 10)
- ✅ Tự động phát hiện khi người chơi join/leave

### 🎮 Nút tương tác
- 📋 **Copy Server IP** - Copy IP server để kết nối
- 📦 **Download Mods** - Link tải mods từ Google Drive
- 🔄 **Restart Server** - Khởi động lại server (chỉ Admin)

### 📝 Logging
- ✅ Ghi log người chơi join/leave server
- ✅ Ghi log lỗi kết nối server
- ✅ Ghi log khi restart server
- ✅ Ghi log khi bot khởi động

### 🛠️ Commands
| Command | Quyền | Mô tả |
|---------|-------|-------|
| `!mcstatus` | Everyone | Force refresh status ngay lập tức |
| `!mcpanel` | Admin | Tạo lại status panel nếu bị xóa |
| `!mclog` | Admin | Xem 15 dòng log cuối của server |

---

## 🚀 Cài đặt

### Yêu cầu hệ thống
- Python 3.8 trở lên
- Ubuntu/Debian Linux (cho VPS)
- Screen (để chạy Minecraft server)

### 1. Clone hoặc tải code
```bash
cd /root/minecraft
# Upload các file: bot.py, requirements.txt
```

### 2. Cài đặt thư viện Python
```bash
pip3 install -r requirements.txt
```

Hoặc cài thủ công:
```bash
pip3 install discord.py
pip3 install mcstatus
pip3 install python-dotenv
```

### 3. Tạo Discord Bot

1. Truy cập [Discord Developer Portal](https://discord.com/developers/applications)
2. Tạo **New Application**
3. Vào tab **Bot** → Reset Token → Copy token
4. Vào tab **OAuth2** → URL Generator:
   - Chọn scope: `bot`
   - Chọn permissions: `Administrator` (hoặc tối thiểu: Send Messages, Embed Links, Use External Emojis)
5. Copy URL và mời bot vào server Discord

### 4. Cấu hình file `.env`

Tạo file `.env` trong thư mục `/root/minecraft`:
```bash
nano .env
```

Nội dung:
```env

```

**Lưu ý:** Thay đổi các giá trị phù hợp với server của bạn.

### 5. Bảo mật file `.env`
```bash
chmod 600 .env
```

### 6. Lấy Discord IDs

Bật **Developer Mode** trong Discord:
- User Settings → Advanced → Developer Mode

**Lấy Channel ID:**
- Right-click vào channel → Copy Channel ID

**Lấy Role ID:**
- Server Settings → Roles → Right-click role → Copy Role ID

---

## 🎯 Chạy Bot

### Chạy thử nghiệm
```bash
python3 bot.py
```

### Chạy nền với Screen
```bash
screen -dmS discord-bot python3 bot.py
```

Kiểm tra:
```bash
screen -r discord-bot  # Xem log
# Ctrl+A+D để thoát mà không tắt
```

### Chạy tự động với Systemd (khuyến nghị)

Tạo file service:
```bash
sudo nano /etc/systemd/system/minecraft-bot.service
```

Nội dung:
```ini
[Unit]
Description=Minecraft Discord Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/minecraft
ExecStart=/usr/bin/python3 /root/minecraft/bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Kích hoạt:
```bash
sudo systemctl daemon-reload
sudo systemctl enable minecraft-bot
sudo systemctl start minecraft-bot
```

Kiểm tra status:
```bash
sudo systemctl status minecraft-bot
```

Xem log:
```bash
sudo journalctl -u minecraft-bot -f
```

---

## 📁 Cấu trúc thư mục
```
/root/minecraft/
├── bot.py              # Code chính của bot
├── .env                # Config & token (KHÔNG share)
├── requirements.txt    # Danh sách thư viện
├── start.sh            # Script khởi động MC server
├── logs/               # Logs của Minecraft server
│   └── latest.log
└── server.jar          # Minecraft server
```

---

## 🔧 Cấu hình

### Thay đổi tần suất cập nhật

Mặc định: 5 phút. Để thay đổi, sửa trong `bot.py`:
```python
@tasks.loop(minutes=5)  # Đổi thành số phút mong muốn
async def update_status():
```

### Thay đổi số lượng players hiển thị

Mặc định: 10 players. Để thay đổi:
```python
player_list = "\n".join([f"• {p.name}" for p in status.players.sample[:10]])
#                                                                        ^^ Đổi số này
```

### Thay đổi số dòng log hiển thị

Mặc định: 15 dòng. Để thay đổi trong command `!mclog`:
```python
f"tail -n 15 {log_file}",
#        ^^ Đổi số này
```

---

## 🐛 Troubleshooting

### Bot không online?
```bash
# Kiểm tra bot có chạy không
ps aux | grep bot.py

# Kiểm tra log
sudo journalctl -u minecraft-bot -n 50
```

### Không kết nối được Minecraft server?
```bash
# Kiểm tra server có chạy không
screen -ls

# Kiểm tra port
netstat -tulpn | grep 25565

# Test ping thủ công
pip3 install mcstatus
python3 -c "from mcstatus import JavaServer; print(JavaServer.lookup('ip_here').status())"
```

### Nút Restart không hoạt động?

1. Kiểm tra bạn có role Admin đúng không
2. Kiểm tra `SERVER_STOP_COMMAND` đúng chưa:
```bash
   screen -S minecraft -X quit  # Phải có screen session tên "minecraft"
```
3. Kiểm tra `SERVER_START_SCRIPT` có quyền execute:
```bash
   chmod +x /root/minecraft/start.sh
```

### File `.env` không load được?
```bash
# Kiểm tra file có tồn tại
ls -la /root/minecraft/.env

# Kiểm tra nội dung
cat /root/minecraft/.env

# Test load .env
python3 -c "from dotenv import load_dotenv; import os; load_dotenv(); print(os.getenv('DISCORD_TOKEN'))"
```

---

## 🔐 Bảo mật

### ⚠️ QUAN TRỌNG

1. **KHÔNG BAO GIỜ** commit file `.env` lên GitHub
2. **KHÔNG BAO GIỜ** share Discord token công khai
3. Nếu token bị lộ → Reset ngay tại Discord Developer Portal

### .gitignore

Nếu dùng Git, tạo file `.gitignore`:
```
.env
__pycache__/
*.pyc
*.log
```

### Quyền file
```bash
chmod 600 .env          # Chỉ owner đọc/ghi
chmod 700 bot.py        # Owner thực thi
chmod 700 start.sh      # Owner thực thi
```

---

## 📊 Screenshots

### Status Panel
```
🟢 Minecraft Server Online

👥 Players: 3 / 20
🧱 Version: Fabric 1.21.7
⏱ Ping: 45 ms

🌍 Server Address: 14.225.206.131:25565

🎮 Online Players:
- Player1
- Player2
- Player3

Fabric 1.21.7 • Auto-updates every 5 minutes

[📦 Download Mods] [📋 Copy Server IP] [🔄]
```

### Log Channel
```
🤖 Bot Started
Minecraft status bot is now online

➕ Player1 joined the server
➕ Player2 joined the server
➖ Player1 left the server

🔄 Server Restart Initiated
Restarted by @Admin

✅ Server Restarted Successfully
Server is booting up...
```

---

## 🛠️ Tùy chỉnh nâng cao

### Thêm emoji custom

Thay đổi emoji trong các nút:
```python
discord.ui.Button(
    label="Download Mods",
    emoji="📦",  # Đổi emoji tại đây
    ...
)
```

### Thêm thông tin khác vào embed
```python
embed.add_field(
    name="🌐 Website",
    value="https://your-website.com",
    inline=False
)
```

### Thay đổi màu embed
```python
# Xanh lá: discord.Color.green()
# Đỏ: discord.Color.red()
# Cam: discord.Color.orange()
# Xanh dương: discord.Color.blue()
# Tùy chỉnh: discord.Color.from_rgb(255, 0, 0)
```

---

## 🤝 Đóng Góp

Dự án vẫn đang được phát triển và hoàn thiện. Chúng tôi hoan nghênh mọi đóng góp!

### Cách Đóng Góp

1. **Fork** repository này
2. Tạo **branch** mới cho tính năng của bạn:
```bash
   git checkout -b feature/TenTinhNang
```
3. **Commit** thay đổi:
```bash
   git commit -m "Thêm tính năng XYZ"
```
4. **Push** lên branch:
```bash
   git push origin feature/TenTinhNang
```
5. Tạo **Pull Request**

### Báo Lỗi

Nếu bạn phát hiện lỗi, vui lòng:
1. Kiểm tra [Issues](https://github.com/BiOneIsDaBest/discord-minecraft-bot/issues) xem đã có ai báo chưa
2. Nếu chưa, tạo issue mới với:
   - Mô tả chi tiết lỗi
   - Các bước tái hiện
   - Screenshots (nếu có)
   - Log lỗi

### Đề Xuất Tính Năng

Có ý tưởng tính năng mới? Tạo issue với label `enhancement`!

---

## 📊 Thống Kê Dự Án

- **Ngôn ngữ chính**: Python 3.8+
- **Framework**: Discord.py 2.3+
- **Tính năng**: Auto-monitoring, Restart, Logging
- **Commands**: 3 lệnh (mcstatus, mcpanel, mclog)
- **Real-time tracking**: Player join/leave detection

---

## 📚 Tài liệu tham khảo

- [Discord.py Documentation](https://discordpy.readthedocs.io/)
- [Discord Developer Portal](https://discord.com/developers/docs)
- [MCStatus Documentation](https://mcstatus.readthedocs.io/)
- [Python-dotenv Documentation](https://pypi.org/project/python-dotenv/)

---

## 📄 Bản Quyền

**© 2026 BiOneIsDaBest - All Rights Reserved**

Dự án này thuộc bản quyền của **BiOneIsDaBest**.

### 📞 Liên Hệ

- **Discord**: [BiOneIsDaBest](https://discord.com/users/1146990393167200276)
- **GitHub**: [BiOneIsDaBest](https://github.com/BiOneIsDaBest)

### ⚖️ Điều Khoản Sử Dụng

> ⚠️ **Quan trọng**: Nếu bạn **mượn để sử dụng hoặc test**, **vui lòng ghi rõ nguồn** như sau:
```
Bot gốc được phát triển bởi BiOneIsDaBest
Discord: discord.com/users/1146990393167200276
GitHub: github.com/BiOneIsDaBest/discord_bionebot-mc-status
```

**Không được phép**:
- ❌ Sử dụng cho mục đích thương mại mà không có sự cho phép
- ❌ Xóa hoặc thay đổi thông tin bản quyền
- ❌ Phân phối lại mà không ghi nguồn

**Được phép**:
- ✅ Sử dụng cho mục đích cá nhân, học tập
- ✅ Fork và chỉnh sửa (với ghi nguồn)
- ✅ Đóng góp vào dự án gốc

---

## 🙏 Lời Cảm Ơn

Cảm ơn bạn đã quan tâm đến **Minecraft Discord Bot**!

Nếu dự án này hữu ích với bạn, hãy cho một ⭐ trên GitHub!

**Đặc biệt cảm ơn:**
- Discord.py team vì framework tuyệt vời
- MCStatus contributors vì thư viện ping Minecraft server

---

<div align="center">

**Made with ❤️ by BiOneIsDaBest**

[![Discord](https://img.shields.io/badge/Discord-BiOneIsDaBest-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discord.com/users/1146990393167200276)
[![GitHub](https://img.shields.io/badge/GitHub-BiOneIsDaBest-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/BiOneIsDaBest)

[⬆ Về đầu trang](#-minecraft-discord-bot)

</div>
