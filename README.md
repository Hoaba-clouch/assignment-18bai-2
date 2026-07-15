# Hệ thống Đăng ký Workshop cho Sinh viên

Đây là một hệ thống API được xây dựng bằng FastAPI để quản lý việc đăng ký workshop cho sinh viên, giải quyết các vấn đề phát sinh từ việc quản lý thủ công bằng Google Form và Excel.

## Mục tiêu

Hệ thống giúp quản lý: 
- Thông tin sinh viên.
- Thông tin workshop.
- Quá trình đăng ký workshop của sinh viên.

## Các Chức năng chính

### Quản lý Sinh viên
- Tạo sinh viên mới.
- Xem danh sách sinh viên.
- Xem danh sách workshop mà một sinh viên đã đăng ký.

### Quản lý Workshop
- Tạo workshop mới với giới hạn số người tham gia và thời gian bắt đầu.
- Xem danh sách workshop.
- Xem chi tiết workshop.
- Xem danh sách sinh viên đã đăng ký một workshop cụ thể.

### Đăng ký Workshop
- Cho phép sinh viên đăng ký một workshop cụ thể.
- Hủy đăng ký workshop.

### Các ràng buộc nghiệp vụ được xử lý
- Không cho phép đăng ký trùng lặp một workshop.
- Không cho phép đăng ký workshop đã đóng hoặc đã bị hủy.
- Không cho phép đăng ký vượt quá số lượng người tham gia tối đa của workshop.
- Không cho phép sinh viên không tồn tại hoặc không hoạt động đăng ký.
- Không cho phép đăng ký workshop không tồn tại.
- Không cho phép đăng ký workshop đã bắt đầu.

## Cấu trúc Dự án

```
.  
├── main.py             # File chính khởi tạo FastAPI app và tích hợp các router
├── database.py         # Cấu hình kết nối cơ sở dữ liệu SQLAlchemy
├── models.py           # Định nghĩa các mô hình ORM (Student, Workshop, Registration)
├── schemas.py          # Định nghĩa các Pydantic schema cho request/response validation
└── routers/            # Chứa các API endpoint logic cho từng tài nguyên
    ├── __init__.py
    ├── students.py     # API cho quản lý sinh viên
    ├── workshops.py    # API cho quản lý workshop
    └── registrations.py # API cho quản lý đăng ký
```

## Hướng dẫn chạy chương trình

### 1. Cài đặt môi trường

Đảm bảo bạn đã cài đặt Python 3.8+.

```bash
pip install fastapi uvicorn pymysql sqlalchemy
```

### 2. Cấu hình cơ sở dữ liệu

Hệ thống sử dụng MySQL. Bạn cần tạo một cơ sở dữ liệu MySQL và cập nhật thông tin kết nối trong file `database.py`:

```python
# database.py
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://user:password@host:port/dbname"
```

Ví dụ:
`SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:your_password@localhost:3306/workshop_db"`

### 3. Khởi tạo cơ sở dữ liệu

Hệ thống sẽ tự động tạo các bảng khi khởi động nếu chưa có. Đảm bảo MySQL server của bạn đang chạy.

### 4. Chạy ứng dụng FastAPI

```bash
uvicorn main:app --reload
```

Ứng dụng sẽ chạy tại `http://127.0.0.1:8000`. Bạn có thể truy cập tài liệu API tự động tại `http://127.0.0.1:8000/docs` (Swagger UI) hoặc `http://127.0.0.1:8000/redoc` (ReDoc).

## Các Quyết định thiết kế

-   **Trạng thái Workshop:** `OPEN`, `CLOSED`, `CANCELLED`. Workshop `OPEN` và `start_time` chưa đến mới cho phép đăng ký.
-   **Trạng thái Sinh viên:** `ACTIVE`, `INACTIVE`. Chỉ sinh viên `ACTIVE` mới được phép đăng ký.
-   **Hủy đăng ký:** Thay đổi trạng thái (`status`) của bản ghi `Registration` từ `REGISTERED` sang `CANCELLED` để giữ lịch sử, đồng thời giảm số lượng người tham gia hiện tại của workshop.
-   **Sinh viên không hoạt động:** Không được phép đăng ký.
-   **Workshop đã bắt đầu:** Không được phép đăng ký (kiểm tra `start_time`).
-   **Workshop bị hủy:** Không cho phép đăng ký mới. Các đăng ký cũ vẫn giữ nguyên trạng thái `REGISTERED` trong bảng `Registration` nhưng workshop đã bị hủy sẽ không được hiển thị trong các danh sách workshop đang hoạt động và không thể đăng ký thêm. Có thể thêm logic cập nhật trạng thái các đăng ký cũ thành `WORKSHOP_CANCELLED` nếu cần audit chi tiết hơn.
-   **Email/Mã sinh viên:** Cả `student_code` và `email` đều là duy nhất.
-   **Dữ liệu trả về API:** Dữ liệu phẳng cho các CRUD cơ bản. Đối với các endpoint lấy quan hệ (ví dụ: workshop của sinh viên), trả về danh sách các đối tượng lồng nhau (list of workshop objects).
-   **Tách chức năng:** Project được tổ chức với các module `schemas`, `models`, `crud`, `routers` để dễ quản lý và mở rộng.
