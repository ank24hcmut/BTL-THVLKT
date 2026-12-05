# BTL Câu 3B – SpO₂ Analyzer

Ứng dụng Streamlit đọc dữ liệu MATLAB `.mat`, phân tích tín hiệu SpO₂, phát hiện các đợt giảm dưới ngưỡng và xuất kết quả.

## Giao diện

Ứng dụng sử dụng bố cục sáng xanh dương: thanh bên trái để tải dữ liệu/cài đặt, các thẻ chỉ số tổng quan, đồ thị tín hiệu, bảng thống kê, danh sách đợt giảm và khu vực xuất kết quả.

## Cấu trúc dự án

- `app.py`: giao diện Streamlit và luồng tương tác.
- `spo2_core.py`: các hàm kiểm tra, phân tích tín hiệu và phát hiện đợt giảm SpO₂.
- `requirements.txt`: các thư viện Python cần cài.
- `.streamlit/config.toml`: cấu hình màu chủ đạo và giao diện sáng của Streamlit.
- `01_phan_tich_SpO2.ipynb`: notebook Colab dùng để khảo sát và kiểm thử (không bắt buộc để chạy giao diện).

## Quy tắc phát hiện

- Một mẫu được xem là thấp khi `SpO2 < threshold` (mặc định 95%).
- Các mẫu thấp phải liên tục; khoảng trống thời gian lớn hơn 1,5 lần khoảng lấy mẫu trung vị sẽ ngắt một đợt.
- Thời lượng một đợt được tính bằng `thời điểm mẫu cuối - thời điểm mẫu đầu + khoảng lấy mẫu trung vị`.
- Chỉ ghi nhận đợt có thời lượng ít nhất 5 giây (mặc định).
- Tần suất = số đợt đạt điều kiện / thời lượng bản ghi (giờ).

## Lưu ý về đơn vị thời gian

Code hiện giả định cột thứ nhất của biến `SpO2` có đơn vị giây. File demo có khoảng lấy mẫu trung vị xấp xỉ 0,1 đơn vị thời gian (tương ứng 10 Hz nếu đơn vị đó là giây). Cần xác nhận đơn vị Time từ tài liệu dữ liệu gốc hoặc giảng viên trước khi kết luận về thời lượng 5 giây và tần số Hz.

## Chạy trên máy tính

```bash
python -m venv .venv
```

Kích hoạt môi trường ảo rồi cài thư viện:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Mở địa chỉ local mà Streamlit hiển thị (thường là `http://localhost:8501`) và tải file `.mat` có chứa biến `SpO2` dạng ma trận với ít nhất hai cột `[Time, SpO2]`.

## Triển khai Streamlit Community Cloud

Đưa `app.py`, `spo2_core.py`, `requirements.txt`, `README.md` và thư mục `.streamlit` lên repository GitHub. Trên Streamlit Community Cloud, chọn repository, branch và entrypoint `app.py`.

`01_phan_tich_SpO2.ipynb` có thể giữ ở GitHub để lưu quá trình thử nghiệm, nhưng không phải dependency của ứng dụng Streamlit.
