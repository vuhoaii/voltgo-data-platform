# Kết nối Power BI Desktop

Hai báo cáo chạy sẵn trong output là HTML. Thư mục này chứa hai truy vấn Power Query M, công thức DAX và theme để tự dựng báo cáo Power BI. Không có tệp PBIX.

1. Chạy CHAY_FULL.cmd. Kiểm tra PostgreSQL ở localhost cổng 55433, database voltgo.
2. Trong Power BI Desktop, tạo hai Blank Query, dán nội dung Energy.pq và Finance.pq vào Advanced Editor và đổi tên truy vấn thành Energy và Finance. Dùng thông tin đăng nhập lab hoặc tạo người đọc riêng rồi cấp role voltgo_bi theo sql/readonly.sql.
3. Chọn Close & Apply. Thêm từng measure từ Measures.dax riêng biệt. Đặt Gap Rate ở định dạng phần trăm. Có thể dùng VoltGo.json làm theme.
4. Trang điện năng nên có bộ lọc report_date và scenario chọn một, các thẻ Input kWh, Gap kWh, Gap Rate, Alerts và bảng theo station_name. Với ngày 21/12, bộ clean phải ra 10,5% và 1 trạm vượt ngưỡng.
5. Trang tài chính dùng Finance, lọc theo report_date và financial_status. Đặt invoice_id, expected_bill, billed_vnd, paid_net, fee_vnd, bank_vnd và ba cột gap cạnh nhau. Không JOIN trực tiếp hai bảng theo station_id vì khác độ chi tiết.

Nếu chỉ có bản mẫu ngoại tuyến, nhập hai CSV stg_energy và payment_reconciliation bằng Power BI. Đặt kiểu số dùng dấu thập phân chấm, cột measurable là True/False. Không cần PostgreSQL để xem hai dashboard HTML.
