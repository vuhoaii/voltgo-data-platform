# Từ điển dữ liệu và bài tập

| Nguồn hoặc kết quả | Mỗi dòng đại diện cho | Khóa hoặc phép tính |
|---|---|---|
| csms.stations, chargers, charging_ports | Một trạm, trụ hoặc cổng | station_id, charger_id, port_id |
| csms.charging_sessions | Một lần sạc | session_id, nối sang port_id |
| meter.jsonl | Một mốc công tơ | event_id, timestamp, meter_kwh tích lũy |
| internal_consumption | Một thiết bị nội bộ của trạm trong ngày | record_date, station_id, device_type |
| dw.fact_daily_energy | Trạm trong ngày theo kịch bản | report_date, station_id, scenario |
| mart.stg_energy | Fact điện năng đã ghép tên trạm | measurable cho biết có thể tính chênh lệch |
| mart.network_daily | Toàn mạng mỗi ngày theo kịch bản | Chỉ cộng các trạm measurable |
| mart.review_queue | Dòng cần kiểm tra | Bao gồm cảnh báo, dữ liệu thiếu và bản tin lặp |
| demo.invoices | Hóa đơn mỗi phiên | Giá gốc, giảm giá và credit_vnd |
| demo.payment_events | Lần thử thanh toán hoặc hoàn tiền | Tính khoản SUCCESS, đảo dấu REFUND |
| demo.settlements | Tiền về ngân hàng theo hóa đơn giả lập | bank_vnd, fee_vnd |
| mart.payment_reconciliation | Phiên và hóa đơn sau khi tổng hợp giao dịch | session_id |
| mart.station_economics | Kết quả kinh tế mô phỏng theo trạm và ngày sạch | Không tính lại kịch bản dirty |

## Kiểm tra tiền

1. **pricing_gap** bằng số tiền ghi trên hóa đơn trừ giá dự kiến từ điện năng, đơn giá và giảm giá. Mẫu dùng 4.000 đồng/kWh và giảm 10% cho phiên đầu tiên mỗi trạm.
2. **collection_gap** bằng hóa đơn sau giảm trừ trừ tổng tiền thu ròng. Hóa đơn 440.000 đồng, lần đầu thất bại, lần sau thành công 424.000 đồng cho kết quả 16.000 đồng.
3. **settlement_gap** bằng tiền thu ròng trừ phí và tiền ngân hàng. Ví dụ đã thu 160.000 đồng, phí 1.600 đồng, về ngân hàng 155.400 đồng thì chênh 3.000 đồng.
4. **estimated_margin_vnd** lấy hóa đơn ròng trừ chi phí điện đầu vào, phí và chi phí chung. Mẫu dùng giá mua 2.500 đồng/kWh, phí 1% và chi phí chung 200.000 đồng mỗi trạm mỗi ngày. Đây là phép tính quản trị giả lập, chưa xử lý thuế hoặc độ trễ đối soát ngân hàng.

## Bài tập tự kiểm tra

- Dùng output/payment_reconciliation.csv tìm tất cả phiên có attempts lớn hơn 1. So sánh số tiền thực thu với hóa đơn, không cộng giao dịch thất bại.
- So sánh tỷ lệ toàn mạng bằng 105 chia 1.000 với trung bình đơn giản của ba tỷ lệ. Giải thích vì sao phải dùng trọng số điện đầu vào.
- Thử bổ sung CSV nội bộ còn thiếu theo CHAY_NHE.md. Giữ nguyên dữ liệu nguồn bằng --existing.
- Chạy python benchmark.py để xem kích thước JSONL thô và Parquet Silver. Hai định dạng có cấu trúc khác nhau, số đo chỉ áp dụng bộ dữ liệu tổng hợp này.
