# ÄÆ°a project lÃªn GitHub

Báº£n nÃ y lÃ  source Ä‘á»™c láº­p Ä‘á»ƒ lÃ m repository, khÃ´ng pháº£i báº£n backup database. **KhÃ´ng giáº£i nÃ©n Ä‘Ã¨ vÃ o D:\VoltGo_Full Ä‘ang cháº¡y.**

1. Giáº£i nÃ©n ZIP á»Ÿ má»™t thÆ° má»¥c riÃªng. Má»Ÿ PowerShell táº¡i thÆ° má»¥c `VoltGo_GitHub` chá»©a README.md.
2. Kiá»ƒm tra Git: `git --version`.
3. Táº¡o repo trá»‘ng trÃªn https://github.com/new. Äá» xuáº¥t tÃªn `voltgo-data-platform`, mÃ´ táº£ `EV charging energy and payment reconciliation data platform`. Chá»n Private náº¿u muá»‘n xem xÃ©t trÆ°á»›c, hoáº·c Public náº¿u sáºµn sÃ ng cÃ´ng bá»‘. KhÃ´ng cáº§n Initialize README hay .gitignore trÃªn GitHub.
4. Cháº¡y láº§n lÆ°á»£t:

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

Thay YOUR_USERNAME báº±ng username tÃ i khoáº£n GitHub, khÃ´ng gÃµ dáº¥u ngoáº·c bao quanh. Náº¿u mÃ¡y chÆ°a cÃ³ danh tÃ­nh Git, cáº¥u hÃ¬nh user.name vÃ  user.email riÃªng cho repo trÆ°á»›c commit. Git Credential Manager cÃ³ thá»ƒ yÃªu cáº§u Ä‘Äƒng nháº­p; hoÃ n thÃ nh Ä‘Äƒng nháº­p trÃªn mÃ¡y, khÃ´ng gá»­i máº­t kháº©u/token qua chat.

5. Xem trang Code: README, sÆ¡ Ä‘á»“ Mermaid, docs, source, demo. Xem tab Actions. Náº¿u fail, xem log; khÃ´ng xem workflow má»›i lÃ  báº±ng chá»©ng PASS trÆ°á»›c khi nÃ³ cháº¡y.
6. NÃªn bá»• sung áº£nh do chÃ­nh m cháº¡y: mÃ n Airflow cáº£ ba task xanh, Grafana, RustFS vÃ  bÃ¡o cÃ¡o Ä‘iá»‡n/tÃ i chÃ­nh (áº©n thÃ´ng tin nháº¡y cáº£m). CÃ³ thá»ƒ Ä‘á»ƒ áº£nh trong `docs/screenshots/` vÃ  chÃ¨n liÃªn káº¿t tÆ°Æ¡ng Ä‘á»‘i trong README. KhÃ´ng Ä‘Äƒng áº£nh chá»©a token/máº­t kháº©u hoáº·c thÃ´ng tin cÃ¡ nhÃ¢n.
7. TrÆ°á»›c má»—i commit/push, cháº¡y `git status --short` vÃ  báº£o Ä‘áº£m khÃ´ng cÃ³ .env, data, lake, output, file backup, Docker disk hay credentials. Dá»¯ liá»‡u tÃ i chÃ­nh máº«u nhá» trong docs/demo chá»‰ lÃ  dá»¯ liá»‡u giáº£ láº­p.

Náº¿u copy báº£n nÃ y Ä‘á»ƒ cháº¡y thá»­ láº¡i Docker, dá»«ng báº£n cÅ© trÆ°á»›c hoáº·c cáº¥u hÃ¬nh project name/ports/volumes riÃªng; cáº£ hai cÃ³ chung tÃªn compose project voltgo-full. KhÃ´ng dÃ¹ng down -v vá»›i dá»¯ liá»‡u cáº§n giá»¯.

