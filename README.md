# PetCare Studio - Quản lý thú cưng

Đồ án gồm 2 giao diện:

- `app_desktop_html.py`: bản chính dùng HTML/CSS/JavaScript, chạy qua `pywebview` và lưu dữ liệu bằng SQLite.
- `main.py`: bản customtkinter cũ.

## Yêu cầu

- Python 3.9+
- Cài thư viện:

```bash
pip install -r requirements.txt
```

## Chạy bản HTML chính

```bash
python app_desktop_html.py
```

## Chạy bản customtkinter cũ

```bash
python main.py
```

## Tài khoản mặc định

| Loại | Username | Password |
| --- | --- | --- |
| Admin | admin | admin123 |

## Chức năng bản HTML

| Module | Mô tả |
| --- | --- |
| Đăng nhập | Đăng ký, đăng nhập, quên mật khẩu |
| Cửa hàng | Xem, tìm kiếm, lọc sản phẩm, thêm vào giỏ |
| Giỏ hàng | Chỉnh số lượng, chọn địa chỉ, thanh toán |
| Đơn hàng | Xem trạng thái, hủy đơn khi còn chờ xử lý |
| Thú cưng | Thêm, sửa, xóa hồ sơ thú cưng |
| Sức khỏe | Nhập triệu chứng, phân tích cơ bản, lưu lịch sử |
| Spa | Chọn dịch vụ, tính giá theo cân nặng, đặt lịch |
| Hotel | Đặt phòng theo số ngày |
| Lịch đặt | Xem và hủy lịch spa/hotel |
| Quản trị | Quản lý sản phẩm, đơn hàng, booking, combo, dịch vụ, phòng và user |

## Cấu trúc chính

```text
QuanLyThuCung/
├── app_desktop_html.py
├── main.py
├── requirements.txt
├── pet.db
├── web/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── assets/
├── database/
└── gui/
```
