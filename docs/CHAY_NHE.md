# VoltGo DE · Đối soát điện năng trạm sạc

**Mở ngay** bằng cách vào `docs/demo` rồi nhấp đúp `dashboard.html`. Dữ liệu mẫu từ 21 đến 23/12/2026 đã nằm trong file, không cần kết nối Internet để xem. Thử chuyển từ “Đầy đủ” sang “Mô phỏng lỗi” và chọn ngày khác. Nút tải CSV xuất đúng ngày và kịch bản đang xem.

## 1 · Chạy trên Windows

Giải nén toàn bộ ZIP vào thư mục riêng, ví dụ `E:\VoltGo_DE`. Đóng các file CSV đang mở trong Excel trước khi chạy lại. Chọn một trong hai cách.

| Mục tiêu | Nhấp đúp | Cần có |
|---|---|---|
| Xem cách SQL biến đổi 3 nguồn dữ liệu, chạy nhanh trên laptop | CHAY_LOCAL.cmd | Python 3.12 64-bit, Internet lần đầu để cài DuckDB trong .venv |
| Thực hành đọc PostgreSQL và ghi kho dữ liệu, lưu thêm bản sao RustFS | CHAY_DOCKER.cmd | Docker Desktop, Linux containers, Internet để tải image và thư viện |

Hai cách đều tạo dữ liệu giả lập 3 ngày, mỗi ngày 3 trạm và 2 kịch bản. Cả hai ghi vào cùng thư mục dự án nên hãy chạy lần lượt. Đợi dòng SUCCESS rồi xem dashboard. Dữ liệu thật của doanh nghiệp không được sử dụng.

**Chạy bằng PowerShell với Docker** nếu muốn theo dõi từng bước.

```powershell
docker compose up -d db minio
docker compose build etl
docker compose run --rm etl
Start-Process .\output\dashboard.html
```

Xem trạng thái bằng `docker compose ps`, xem log nguồn bằng `docker compose logs db minio`. Dừng dịch vụ bằng `docker compose down`. Lệnh này giữ volume dữ liệu. Nếu sửa Python, SQL hoặc template, chạy lại bước build trước khi chạy etl.

**Chạy bằng Python** trong thư mục đã giải nén.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install duckdb==1.5.6
.\.venv\Scripts\python.exe run.py --days 3
```

Nếu lệnh py không có, dùng python. Nếu máy chặn file lệnh tải xuống, mở PowerShell và dùng các lệnh trên.

## 2 · Bài toán và luồng chạy

Phòng vận hành muốn biết mỗi trạm nhận bao nhiêu điện, giao cho xe bao nhiêu và sử dụng nội bộ bao nhiêu. Chênh lệch vượt 5% cần điều tra. Đây là ngưỡng do bài tập đặt ra, chưa đủ để kết luận có thất thoát.

1. **Nguồn** · `generate.py` sinh 5 phiên sạc mỗi trạm, công tơ tích lũy theo mốc 10 giây và CSV điện nội bộ của bốn loại thiết bị. Dữ liệu có thể tái tạo. Bản Docker nạp 4 bảng CSMS lưu trong PostgreSQL. Hai kịch bản dùng chung các phiên, khác nhau ở cảm biến và file nội bộ.
2. **Trích xuất** · `pipeline/storage.py` đọc lại các bảng danh mục và phiên có thời gian giao với ngày cần xử lý, theo giờ Việt Nam. Các lệnh đọc của một ngày dùng cùng một snapshot PostgreSQL. Bản local đọc trực tiếp 4 file CSMS.
3. **Bronze** · `run.py` lưu bản trích xuất CSMS, JSONL công tơ và điện nội bộ vào phân vùng ngày. Nếu thiếu cả tệp nội bộ thì ghi log và tạo CSV chỉ có tiêu đề để gắn trạng thái thiếu dữ liệu.
4. **Silver** · `pipeline/transform.py` và `sql/transform.sql` dùng DuckDB để ép kiểu, kiểm tra khóa, loại trùng theo event_id, tìm công tơ giảm, ghép phiên với trạm và ghi Parquet nén ZSTD. Có thể xem bản ghi trùng hoặc xung đột trong meter_review.csv.
5. **Gold** · Từng nguồn được tổng hợp độc lập theo trạm và ngày trước khi ghép. Xuất daily.parquet và report.csv. Chế độ Docker sao chép các tệp Bronze, Silver, Gold lên RustFS qua API S3. Quá trình biến đổi đọc bản cục bộ.
6. **Kho dữ liệu** · Chế độ PostgreSQL ghi `dw.dim_station`, `dw.dim_date` và `dw.fact_daily_energy`. Mỗi lần nạp thay phân vùng ngày và kịch bản trong một giao dịch. Chạy lại không nhân đôi khóa. Hai schema csms và dw dùng chung một server cho bài tập.
7. **Đầu ra** · `output/report.csv` chứa tất cả dòng của lần chạy gần nhất. `review.csv` giữ cả cảnh báo, dữ liệu thiếu và sự kiện lặp. `dashboard.html` đọc dữ liệu nhúng trực tiếp. Nhật ký nằm ở `output/run.log`.

Tìm một phân vùng tại `lake/scenario=clean/date=2026-12-21/`. Tệp Bronze, Silver và Gold được ghi đè theo ngày khi chạy lại. Nếu cần lưu một phiên bản lịch sử, sao chép phân vùng trước khi chạy. PostgreSQL và RustFS lưu độc lập nên nếu lỗi giữa chừng cần xử lý nguyên nhân rồi chạy lại cùng ngày. Chỉ chạy một tiến trình ghi tại một thời điểm.

## 3 · Đọc kết quả và thử khắc phục lỗi

Ngày 21/12, Hà Đông có chỉ số công tơ tăng từ 15.000 đến 15.500 kWh. Năm phiên cộng lại 450 kWh. Điện nội bộ là 35 kWh. Còn lại 15 kWh, tương đương 3%. Cầu Giấy đúng 5% nên chưa cảnh báo. Thanh Xuân chênh 80 trên 300 kWh, tương đương 26,67%. Tỷ lệ chung của ba trạm là 105 trên 1.000 kWh, tức 10,5%.

| Tình huống | Quy tắc |
|---|---|
| OK, ALERT | Từ 0 đến 5% hoặc trên 5%. So sánh trước khi làm tròn |
| NEGATIVE | Điện đã phân bổ vượt điện đầu vào |
| MISSING_BOUNDARY, MISSING_TICKS | Thiếu mốc biên hoặc thiếu mốc giữa ngày |
| MISSING_INTERNAL | Thiếu hoặc sai bộ bốn thiết bị nội bộ |
| CHECK_METER | Công tơ giảm, trạng thái bất thường, mốc không hợp lệ, xung đột hoặc đầu vào không dương |
| CHECK_SESSIONS | Thiếu phiên hoàn tất, trùng mã, phiên không hợp lệ hoặc qua đêm |

Bản lỗi ngày 21/12 loại một sự kiện lặp ở Hà Đông. Cầu Giấy mất mốc chốt ngày, Thanh Xuân thiếu điện nội bộ. Dashboard ghi rõ chỉ 1/3 trạm đủ điều kiện cộng vào tổng. Dấu gạch ngang biểu thị chưa tính được.

**Thử sửa nguồn đến muộn** sau khi chạy local. Dùng PowerShell để bổ sung lại tệp điện nội bộ và xử lý riêng một phân vùng.

```powershell
Copy-Item .\data\2026-12-21_clean\internal_consumption_20261221.csv .\data\2026-12-21_dirty\
.\.venv\Scripts\python.exe run.py --date 2026-12-21 --scenario dirty --existing
```

Kỳ vọng Thanh Xuân chuyển sang ALERT, Cầu Giấy vẫn thiếu mốc chốt. Bỏ `--existing` để sinh lại nguồn mẫu và khôi phục lỗi. Nếu dùng PostgreSQL, `--existing` đọc các phiên từ CSMS đang có và bỏ qua bước ghi nguồn. Dùng chế độ này sau khi tự sửa dữ liệu. Các lệnh mặc định có thể ghi đè nguồn mẫu cùng ngày và cùng mã, chỉ dùng trong database thực hành.

## 4 · Thực hành với PostgreSQL và RustFS

Sau khi chạy Docker, có thể kết nối DBeaver tới máy cục bộ ở cổng 55433 với database và user `voltgo`, mật khẩu lab mặc định `demo-local-pg16`. Mở `sql/explore.sql` để xem các câu truy vấn mẫu. Kiểm tra trực tiếp trong PowerShell bằng

```powershell
docker compose exec db psql -U voltgo -d voltgo -c "SELECT * FROM dw.needs_review ORDER BY report_date, station_id"
docker compose run --rm etl python run.py --pg --s3 --date 2026-12-21 --scenario clean --existing
```

Console RustFS ở [localhost cổng 19001](http://localhost:19001), user `voltgolab`, mật khẩu lab `demo-local-minio`. Bucket `voltgo-lab` chứa phân vùng như thư mục lake. API sử dụng cổng 19000 trên máy chủ. Các cổng được giới hạn ở loopback. Có thể thay mật khẩu bằng VOLTGO_PASSWORD và VOLTGO_MINIO_PASSWORD trong file .env trước lần khởi tạo đầu tiên. Đây là cấu hình lab, không triển khai công khai.

## 5 · Kiểm thử và lịch chạy tùy chọn

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
docker compose run --rm -e VOLTGO_TEST_PG=1 etl python -m unittest discover -v
```

Tám kiểm thử chạy local (gồm hai kiểm thử mô phỏng trạng thái Debezium). Nhóm kiểm thử PostgreSQL ghi và sửa dữ liệu mẫu trên PostgreSQL lab rồi nạp lại nguồn mẫu. Chạy trong môi trường thực hành riêng. Kiểm thử kiểm tra việc đọc trực tiếp thay đổi từ CSMS, chống trùng khi nạp lại, áp dụng ngưỡng 5%, đồng hồ bị reset và dữ liệu đến muộn.

Để chạy lịch 07 giờ Việt Nam, giữ lệnh sau hoạt động khi máy đang bật. Lệnh xử lý dữ liệu mô phỏng sạch ngày hôm trước, thử lại tối đa hai lần khi lỗi. Dùng Ctrl+C để dừng. Khi máy tắt, cần chạy bù bằng --date và --days. Lịch không tự cài vào hệ điều hành.

```powershell
docker compose run --rm etl python schedule_daily.py --pg --s3
```

## 6 · Phạm vi riêng của bản chạy nhẹ

Hai chế độ chạy nhẹ này chạy theo lô từng ngày, dùng Python và DuckDB để thực hành trên laptop. Công tơ được sinh theo bước 10 giây, chưa có Kafka hay MQTT. Có thể phát lại JSON ra terminal bằng `python generate.py --stream --interval 1 --days 1`. Đọc README.md tại thư mục gốc để chạy Spark, Airflow và dbt. Các phiên qua đêm cần dữ liệu đo chi tiết trước khi phân bổ. Báo cáo HTML và CSV thay đổi theo lần chạy. Chưa có thông báo gửi ra ngoài. Mô hình mẫu gồm ba trạm, chưa đo hiệu năng trên quy mô 500 trạm.
