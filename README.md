# SpO₂ Analyzer – BTL Tin học Vật lý kỹ thuật (Câu 3B)

Ứng dụng phân tích tín hiệu bão hòa oxy ngoại vi (SpO₂), được xây dựng bằng **Python** và **Streamlit**. Chương trình cho phép đọc dữ liệu từ tệp MATLAB (`.mat`), trực quan hóa tín hiệu theo thời gian, phát hiện các đợt SpO₂ giảm dưới ngưỡng cài đặt, thống kê kết quả và xuất dữ liệu phân tích.

## 1. Mục tiêu và chức năng

Ứng dụng hỗ trợ các chức năng chính sau:

- Tải và đọc tệp dữ liệu MATLAB (`.mat`) từ máy tính.
- Hiển thị tín hiệu SpO₂ theo thời gian bằng đồ thị tương tác.
- Cho phép thiết lập ngưỡng SpO₂ và thời gian giảm liên tục tối thiểu.
- Phát hiện các đợt có SpO₂ thấp hơn ngưỡng trong khoảng thời gian liên tục đạt yêu cầu.
- Đánh dấu các vị trí/đoạn tín hiệu bất thường trên đồ thị và hiển thị cảnh báo khi phát hiện được đợt giảm.
- Tính số đợt sụt giảm trên mỗi giờ ghi nhận.
- Hiển thị bảng thống kê tín hiệu và giá trị SpO₂ tổng hợp theo từng giây.
- Xuất các bảng kết quả dưới dạng CSV hoặc tải toàn bộ kết quả dưới dạng ZIP.

**Thông số mặc định theo yêu cầu Câu 3B:** ngưỡng SpO₂ là 95% và thời gian giảm liên tục tối thiểu là 5 giây. Người sử dụng có thể điều chỉnh hai thông số này trong giao diện; khi kiểm tra theo đề bài, sử dụng đúng giá trị mặc định nêu trên.

## 2. Công nghệ sử dụng

| Công nghệ/thư viện | Vai trò |
|---|---|
| Python | Ngôn ngữ lập trình |
| Streamlit | Xây dựng giao diện người dùng (GUI) |
| NumPy | Tính toán và xử lý mảng số liệu |
| Pandas | Tổ chức, thống kê và xuất dữ liệu dạng bảng |
| SciPy | Đọc dữ liệu MATLAB `.mat` |
| Plotly | Tạo đồ thị tín hiệu tương tác |

## 3. Cấu trúc repository

```text
BTL-THVLKT/
├── app.py             # Giao diện Streamlit và luồng thao tác của người dùng
├── spo2_core.py       # Kiểm tra dữ liệu và thuật toán phân tích/phát hiện SpO₂
├── requirements.txt   # Danh sách thư viện Python cần cài đặt
└── README.md          # Tài liệu giới thiệu và hướng dẫn sử dụng
```

Notebook `01_phan_tich_SpO2.ipynb` được sử dụng trong Google Colab để khảo sát và thử nghiệm dữ liệu. Notebook không phải là thành phần bắt buộc để chạy ứng dụng Streamlit.

## 4. Định dạng dữ liệu đầu vào

Ứng dụng nhận tệp MATLAB có phần mở rộng `.mat`. Trong tệp cần có biến tên chính xác là **`SpO2`**, được lưu dưới dạng ma trận số có ít nhất hai cột và ít nhất hai dòng:

| Cột | Nội dung |
|---|---|
| Cột thứ nhất | Thời gian ghi nhận mẫu (Time) |
| Cột thứ hai | Giá trị SpO₂ (%) |

Các điều kiện dữ liệu cần đáp ứng:

- Cột thời gian phải có giá trị hữu hạn và tăng nghiêm ngặt theo thứ tự; không được trùng hoặc đảo thứ tự.
- Dữ liệu phải có ít nhất hai mẫu để xác định khoảng lấy mẫu.
- Chương trình hiện **giả định cột thời gian có đơn vị giây**. Cần xác nhận đơn vị này theo tài liệu dữ liệu gốc trước khi diễn giải thời lượng, tần số lấy mẫu hoặc số đợt/giờ.
- Nếu biến `SpO2` không tồn tại hoặc không đúng cấu trúc nêu trên, chương trình sẽ thông báo lỗi đọc/phân tích dữ liệu.

## 5. Nguyên tắc xử lý và phát hiện đợt giảm SpO₂

### 5.1. Điều kiện phát hiện

Một mẫu được xác định là mẫu SpO₂ thấp khi:

$$
\mathrm{SpO}_2(t) < S_{\text{ngưỡng}}
$$

Trong đó, ngưỡng mặc định theo đề bài là 95%. Các mẫu thấp phải xuất hiện liên tục và thời lượng đợt giảm phải đạt tối thiểu 5 giây theo mặc định.

### 5.2. Xác định tính liên tục và thời lượng

- Một mẫu không thấp hơn ngưỡng sẽ kết thúc đoạn giảm đang xét.
- Một khoảng gián đoạn thời gian lớn hơn 1,5 lần khoảng lấy mẫu trung vị cũng được xem là điểm ngắt giữa hai đoạn.
- Thời lượng một đoạn được ước tính theo công thức:

$$
T_{\text{đợt}} = t_{\text{cuối}} - t_{\text{đầu}} + \Delta t_{\text{trung vị}}
$$

Trong đó $\Delta t_{\text{trung vị}}$ là khoảng lấy mẫu trung vị của tín hiệu.

- Chỉ các đoạn có thời lượng lớn hơn hoặc bằng thời gian tối thiểu đã cài đặt mới được tính là một đợt sụt giảm hợp lệ.

### 5.3. Tần suất sụt giảm

Tần suất được tính bằng số đợt giảm thỏa điều kiện chia cho tổng thời lượng bản ghi tính theo giờ:

$$
F = \frac{N_{\text{đợt}}}{T_{\text{ghi nhận}}}
$$

Trong đó $T_{\text{ghi nhận}}$ là tổng thời lượng bản ghi, tính bằng giờ. Đơn vị kết quả là **đợt/giờ**.

## 6. Kết quả và tệp xuất

Sau khi phân tích, ứng dụng hiển thị các thông tin tổng quan như số mẫu, thời lượng bản ghi, tần số lấy mẫu ước tính, SpO₂ trung bình, nhỏ nhất, lớn nhất, số đợt giảm và tần suất đợt giảm/giờ.

Ứng dụng có thể xuất các tệp sau:

| Tên tệp | Nội dung |
|---|---|
| `tong_hop_phan_tich_spo2.csv` | Các chỉ số thống kê tổng quan |
| `cac_dot_sut_giam_spo2.csv` | Danh sách và thông tin từng đợt giảm đạt điều kiện |
| `spo2_theo_tung_giay.csv` | SpO₂ trung bình, nhỏ nhất, lớn nhất và số mẫu trong từng khoảng một giây |
| `du_lieu_spo2_va_co_bat_thuong.csv` | Dữ liệu từng mẫu và cờ xác định mẫu dưới ngưỡng/đợt giảm |
| `do_thi_spo2.html` | Đồ thị tương tác có thể mở bằng trình duyệt |

Các tệp trên được cung cấp riêng dưới dạng CSV và/hoặc gộp trong gói `ket_qua_phan_tich_spo2.zip` ngay trên giao diện.

## 7. Cài đặt và chạy trên máy tính Windows

### Bước 1. Chuẩn bị

Cài đặt Python và giải nén/tải repository về máy tính. Mở PowerShell hoặc Terminal tại thư mục dự án, nơi có các tệp `app.py` và `requirements.txt`.

### Bước 2. Tạo môi trường ảo

```powershell
py -m venv .venv
```

### Bước 3. Kích hoạt môi trường ảo

Trong PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Nếu sử dụng Command Prompt (CMD):

```bat
.venv\Scripts\activate.bat
```

### Bước 4. Cài đặt thư viện

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Bước 5. Khởi chạy ứng dụng

```powershell
streamlit run app.py
```

Sau khi khởi chạy, mở địa chỉ Local URL được hiển thị trong Terminal (thường là `http://localhost:8501`). Tải tệp `.mat` tương thích lên giao diện, thiết lập thông số và nhấn **PHÂN TÍCH DỮ LIỆU**.

## 8. Triển khai trực tuyến bằng Streamlit Community Cloud

Repository được sử dụng để triển khai cần có tối thiểu các tệp:

- `app.py`
- `spo2_core.py`
- `requirements.txt`

Các bước triển khai tổng quát:

1. Đẩy các tệp trên lên repository GitHub.
2. Đăng nhập Streamlit Community Cloud bằng tài khoản GitHub.
3. Tạo ứng dụng mới và chọn đúng repository.
4. Chọn branch `main` và đặt **Main file path** là `app.py`.
5. Triển khai ứng dụng và mở đường dẫn được cấp để kiểm tra.

Khi cập nhật mã nguồn và commit lên branch đang triển khai, Streamlit Community Cloud sẽ phát hiện thay đổi và cập nhật ứng dụng.

## 9. Giới hạn và lưu ý

- Độ chính xác của thời lượng giảm và tần suất đợt/giờ phụ thuộc vào việc xác định đúng đơn vị thời gian trong dữ liệu đầu vào.
- Tần số lấy mẫu được suy ra từ khoảng thời gian trung vị giữa các mẫu và giả định đơn vị thời gian là giây.
- Kết quả phát hiện phụ thuộc vào ngưỡng và thời gian tối thiểu được thiết lập trên giao diện.
- Đây là sản phẩm phục vụ mục đích học tập và thực hành xử lý tín hiệu y sinh; không thay thế thiết bị theo dõi y tế, đánh giá chuyên môn hoặc chẩn đoán lâm sàng.

---

**Đề tài:** Câu 3B – Xử lý tín hiệu y sinh cơ bản: nồng độ bão hòa oxy trong máu (SpO₂)  
**Học phần:** Tin học Vật lý kỹ thuật – Học kỳ 261
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/6cbcf6f4-7739-4796-9101-adbbc8b6413a" />
