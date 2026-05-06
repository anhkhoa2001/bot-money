# Expense Bot - Telegram Personal Finance Bot

Bot ghi chép chi tiêu cá nhân qua Telegram. Nhắn tin theo cú pháp `{số tiền} {nội dung}`, bot tự động phân loại và lưu vào SQLite.

## Cấu trúc dự án

```
bot-money/
├── bot.py              # Main entry, Telegram handlers
├── database.py         # SQLite CRUD
├── parser.py           # Parse "100k cafe" → amount + desc
├── categorizer.py      # Keyword → Category
├── requirements.txt    # Dependencies
├── Procfile            # Railway start command
├── .env.example        # Environment variables template
├── .gitignore
└── expense.db          # SQLite (tự tạo khi chạy, đã gitignore)
```

## Chạy local

### 1. Cài đặt

```bash
python3 -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\Scripts\activate    # Windows
python3 -m pip install -r requirements.txt
```

### 2. Cấu hình

```bash
cp .env.example .env
```

Sửa `.env`, thay `your_bot_token_here` bằng token từ [@BotFather](https://t.me/BotFather):

```
BOT_TOKEN=123456:ABC-DEF...
DATABASE_PATH=expense.db
```

### 3. Chạy bot

```bash
python3 bot.py
```

Bot sẽ log `Bot is ready` nếu khởi động thành công.

## Cách sử dụng

| Lệnh | Mô tả |
|------|--------|
| `100k cafe` | Ghi chi tiêu 100,000đ, tự động phân loại "Ăn uống" |
| `50000 xăng` | Ghi chi tiêu 50,000đ, phân loại "Di chuyển" |
| `/start` | Hiển thị hướng dẫn |
| `/help` | Hiển thị hướng dẫn chi tiết |
| `/thongke` | Xem thống kê chi tiêu tháng hiện tại |

### Hậu tố `k`

- `100k` = 100,000đ
- `200K` = 200,000đ
- `50000` = 50,000đ (không cần hậu tố)

Số tiền tối thiểu: 1,000đ

## Deploy lên Railway

### 1. Push code lên GitHub

```bash
git init
git add .
git commit -m "init: expense bot"
git remote add origin <your-github-repo-url>
git push -u origin main
```

### 2. Tạo project trên Railway

1. Vào [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub repo**
2. Chọn repository vừa push
3. Vào tab **Variables** → thêm:
   - `BOT_TOKEN` = token từ BotFather
   - `DATABASE_PATH` = `/data/expense.db` (nếu dùng persistent volume)

### 3. Cấu hình Persistent Volume (bắt buộc để giữ data)

1. Vào tab **Volumes** → **New Volume**
2. Mount path: `/data`
3. Đặt `DATABASE_PATH=/data/expense.db` trong Variables

### 4. Deploy

Railway tự động deploy khi push code mới. Hoặc trigger manual deploy từ dashboard.

## Phân loại tự động

| Category | Keywords |
|----------|----------|
| Ăn uống | cafe, coffee, phở, cơm, bún, nem, thịt, rau, trứng, bánh, nước, ăn, bia, rượu, gà, pizza, burger, sushi, cháo, mì, hub, hủ tiếu |
| Di chuyển | xăng, grab, bike, taxi, xe, đi lại, công tác, bus, tàu, máy bay, uber, gojek, be |
| Mua sắm | shop, mua, quần áo, giày, túi, điện thoại, laptop, gadget, amazon, shopee, lazada |
| Giải trí | game, phim, nhạc, net, spotify, netflix, youtube, movie |
| Bills | điện, nước, wifi, điện thoại, gas, bill, tiền nhà |
| Sức khỏe | thuốc, bệnh viện, bác sĩ, khám, yoga, gym, fitness |
| Khác | (default) |