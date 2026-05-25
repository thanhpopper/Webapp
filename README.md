# Survey Summary App

Ứng dụng nhỏ dùng Streamlit để tóm tắt phản hồi khảo sát theo cụm, tích hợp OpenRouter/OpenAI.

## Yêu cầu
- Python 3.8+
- Môi trường ảo (virtualenv / conda) khuyến nghị

## Cài đặt
1. Kích hoạt môi trường ảo (ví dụ conda):

```bash
source /home/thanh/miniconda3/etc/profile.d/conda.sh && conda activate webapp
```

2. Cài đặt phụ thuộc:

```bash
pip install -r requirements.txt
```

## Biến môi trường quan trọng
- `OPENROUTER_API_KEY` — API key cho OpenRouter/OpenAI. Có thể đặt trong file `.env` hoặc nhập trực tiếp trong sidebar của ứng dụng.
- `OPENROUTER_API_BASE_URL` — (tuỳ chọn) base URL của API nếu bạn dùng endpoint tuỳ chỉnh. Mặc định app dùng `https://openrouter.ai/api/v1`.

Tạo file `.env` ở thư mục gốc dự án với nội dung mẫu (không commit file này):

```text
OPENROUTER_API_KEY=sk-...your_key_here...
OPENROUTER_API_BASE_URL=https://openrouter.ai/api/v1
```

> Lưu ý: đừng đẩy `.env` chứa secret lên git.

## Chạy ứng dụng

```bash
streamlit run web.py
```

Sau khi mở trang web Streamlit:
- Upload file khảo sát (`.xlsx`, `.xls`, hoặc `.csv`).
- Chọn cột chứa văn bản phản hồi.
- Ở sidebar: bạn có thể để trống mục API Key để dùng biến môi trường `OPENROUTER_API_KEY`, hoặc nhập API key để override.
- Chọn `Chế độ phân cụm`: `KMeans` (tự động phân cụm) hoặc `Nhóm theo cột` (dùng một cột phân nhóm có sẵn trong dữ liệu, ví dụ `Cluster`).
- Nếu dùng `Nhóm theo cột`, chọn cột phân nhóm từ dropdown.
- Nhấn `Tóm tắt phản hồi` để tạo tóm tắt per-cluster.

## Gợi ý vận hành
- Nếu một cụm có nhiều phản hồi, cân nhắc giới hạn số phản hồi gửi cho API (hiện app lấy số phản hồi đầu tiên hoặc nhóm theo cột).
- Nếu thấy lỗi liên quan đến reasoning: bật `Bật reasoning (extra_body)` trong sidebar nếu muốn gửi thêm reasoning.

## Kiểm tra nhanh
Bạn có thể kiểm tra file Python có lỗi cú pháp bằng:

```bash
python -m py_compile web.py
```

## Tiếp theo (tùy chọn)
- Tạo file `.env.example` (không chứa key) để hướng dẫn người dùng.
- Thêm xử lý batching và cache cho các tóm tắt per-cluster để tiết kiệm quota.

---

File chính: [web.py](web.py)
