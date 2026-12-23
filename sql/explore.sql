-- Truy vấn trong DBeaver sau khi chạy bản PostgreSQL.
SELECT * FROM dw.daily_report ORDER BY report_date,scenario,station_id;
SELECT * FROM dw.needs_review ORDER BY report_date DESC, station_id;
-- Tỷ lệ có trọng số, chỉ tính trên các trạm đủ số liệu.
SELECT report_date,scenario, count(*) AS valid_stations,
       round(100 * sum(difference_kwh) / nullif(sum(input_kwh),0), 2) AS gap_pct
FROM dw.daily_report WHERE difference_kwh IS NOT NULL
GROUP BY report_date, scenario ORDER BY report_date, scenario;
