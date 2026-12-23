# Đưa project lên GitHub

Bản này là source độc lập để làm repository, không phải bản backup database. **Không giải nén đè vào D:\VoltGo_Full đang chạy.**

1. Giải nén ZIP ở một thư mục riêng. Mở PowerShell tại thư mục `VoltGo_GitHub` chứa README.md.
2. Kiểm tra Git: `git --version`.
3. Tạo repo trống trên https://github.com/new. Đề xuất tên `voltgo-data-platform`, mô tả `EV charging energy and payment reconciliation data platform`. Chọn Private nếu muốn xem xét trước, hoặc Public nếu sẵn sàng công bố. Không cần Initialize README hay .gitignore trên GitHub.
4. Chạy lần lượt:

```powershell
git init
git branch -M main
git add .
git status --short
git diff --cached --stat
git commit -m "Initial VoltGo data engineering portfolio"
git remote add origin https://github.com/YOUR_USERNAME/voltgo-data-platform.git
git push -u origin main
```

Thay YOUR_USERNAME bằng username tài khoản GitHub, không gõ dấu ngoặc bao quanh. Nếu máy chưa có danh tính Git, cấu hình user.name và user.email riêng cho repo trước commit. Git Credential Manager có thể yêu cầu đăng nhập; hoàn thành đăng nhập trên máy, không gửi mật khẩu/token qua chat.

5. Xem trang Code: README, sơ đồ Mermaid, docs, source, demo. Xem tab Actions. Nếu fail, xem log; không xem workflow mới là bằng chứng PASS trước khi nó chạy.
6. Nên bổ sung ảnh do chính m chạy: màn Airflow cả ba task xanh, Grafana, RustFS và báo cáo điện/tài chính (ẩn thông tin nhạy cảm). Có thể để ảnh trong `docs/screenshots/` và chèn liên kết tương đối trong README. Không đăng ảnh chứa token/mật khẩu hoặc thông tin cá nhân.
7. Trước mỗi commit/push, chạy `git status --short` và bảo đảm không có .env, data, lake, output, file backup, Docker disk hay credentials. Dữ liệu tài chính mẫu nhỏ trong docs/demo chỉ là dữ liệu giả lập.

Nếu copy bản này để chạy thử lại Docker, dừng bản cũ trước hoặc cấu hình project name/ports/volumes riêng; cả hai có chung tên compose project voltgo-full. Không dùng down -v với dữ liệu cần giữ.
