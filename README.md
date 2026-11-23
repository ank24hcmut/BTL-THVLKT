# BTL Câu 3B – Phân tích tín hiệu SpO2

## Cấu trúc
- `01_phan_tich_SpO2.ipynb`: notebook chạy trên Google Colab để kiểm tra và phân tích dữ liệu.
- `spo2_core.py`: các hàm xử lý và phát hiện đợt giảm SpO2.
- `app.py`: giao diện Streamlit.
- `requirements.txt`: thư viện cần cài.

## Giả định cần xác nhận
Code giả định cột thứ nhất của biến `SpO2` có đơn vị giây. File demo hiện có khoảng lấy mẫu 0,1 giây (suy ra 10 Hz theo giả định này). Nếu tài liệu gốc quy định đơn vị khác, cần chuyển đổi Time sang giây trước khi phân tích.

## Quy tắc phát hiện
- Một mẫu được xem là thấp khi `SpO2 < 95`.
- Các mẫu thấp phải liên tục; khoảng trống thời gian lớn hơn 1,5 lần khoảng lấy mẫu trung vị sẽ ngắt một đợt.
- Thời lượng một đợt được tính bằng `thời điểm mẫu cuối - thời điểm mẫu đầu + khoảng lấy mẫu trung vị`.
- Chỉ ghi nhận đợt có thời lượng ít nhất 5 giây.
- Tần suất = số đợt đạt điều kiện / thời lượng bản ghi (giờ).

## Chạy Streamlit trên máy tính
```bash
pip install -r requirements.txt
streamlit run app.py
```

Mở địa chỉ local mà Streamlit hiển thị trong terminal (thường là http://localhost:8501), sau đó tải file `.mat` lên giao diện.

## Triển khai online
Đưa `app.py`, `spo2_core.py`, `requirements.txt` lên một repository GitHub. Trên Streamlit Community Cloud, tạo app mới, chọn repository, branch và file entrypoint `app.py` để deploy.
