# Tá»« Ä‘iá»ƒn dá»¯ liá»‡u vÃ  bÃ i táº­p

| Nguá»“n hoáº·c káº¿t quáº£ | Má»—i dÃ²ng Ä‘áº¡i diá»‡n cho | KhÃ³a hoáº·c phÃ©p tÃ­nh |
|---|---|---|
| csms.stations, chargers, charging_ports | Má»™t tráº¡m, trá»¥ hoáº·c cá»•ng | station_id, charger_id, port_id |
| csms.charging_sessions | Má»™t láº§n sáº¡c | session_id, ná»‘i sang port_id |
| meter.jsonl | Má»™t má»‘c cÃ´ng tÆ¡ | event_id, timestamp, meter_kwh tÃ­ch lÅ©y |
| internal_consumption | Má»™t thiáº¿t bá»‹ ná»™i bá»™ cá»§a tráº¡m trong ngÃ y | record_date, station_id, device_type |
| dw.fact_daily_energy | Tráº¡m trong ngÃ y theo ká»‹ch báº£n | report_date, station_id, scenario |
| mart.stg_energy | Fact Ä‘iá»‡n nÄƒng Ä‘Ã£ ghÃ©p tÃªn tráº¡m | measurable cho biáº¿t cÃ³ thá»ƒ tÃ­nh chÃªnh lá»‡ch |
| mart.network_daily | ToÃ n máº¡ng má»—i ngÃ y theo ká»‹ch báº£n | Chá»‰ cá»™ng cÃ¡c tráº¡m measurable |
| mart.review_queue | DÃ²ng cáº§n kiá»ƒm tra | Bao gá»“m cáº£nh bÃ¡o, dá»¯ liá»‡u thiáº¿u vÃ  báº£n tin láº·p |
| demo.invoices | HÃ³a Ä‘Æ¡n má»—i phiÃªn | GiÃ¡ gá»‘c, giáº£m giÃ¡ vÃ  credit_vnd |
| demo.payment_events | Láº§n thá»­ thanh toÃ¡n hoáº·c hoÃ n tiá»n | TÃ­nh khoáº£n SUCCESS, Ä‘áº£o dáº¥u REFUND |
| demo.settlements | Tiá»n vá» ngÃ¢n hÃ ng theo hÃ³a Ä‘Æ¡n giáº£ láº­p | bank_vnd, fee_vnd |
| mart.payment_reconciliation | PhiÃªn vÃ  hÃ³a Ä‘Æ¡n sau khi tá»•ng há»£p giao dá»‹ch | session_id |
| mart.station_economics | Káº¿t quáº£ kinh táº¿ mÃ´ phá»ng theo tráº¡m vÃ  ngÃ y sáº¡ch | KhÃ´ng tÃ­nh láº¡i ká»‹ch báº£n dirty |

## Kiá»ƒm tra tiá»n

1. **pricing_gap** báº±ng sá»‘ tiá»n ghi trÃªn hÃ³a Ä‘Æ¡n trá»« giÃ¡ dá»± kiáº¿n tá»« Ä‘iá»‡n nÄƒng, Ä‘Æ¡n giÃ¡ vÃ  giáº£m giÃ¡. Máº«u dÃ¹ng 4.000 Ä‘á»“ng/kWh vÃ  giáº£m 10% cho phiÃªn Ä‘áº§u tiÃªn má»—i tráº¡m.
2. **collection_gap** báº±ng hÃ³a Ä‘Æ¡n sau giáº£m trá»« trá»« tá»•ng tiá»n thu rÃ²ng. HÃ³a Ä‘Æ¡n 440.000 Ä‘á»“ng, láº§n Ä‘áº§u tháº¥t báº¡i, láº§n sau thÃ nh cÃ´ng 424.000 Ä‘á»“ng cho káº¿t quáº£ 16.000 Ä‘á»“ng.
3. **settlement_gap** báº±ng tiá»n thu rÃ²ng trá»« phÃ­ vÃ  tiá»n ngÃ¢n hÃ ng. VÃ­ dá»¥ Ä‘Ã£ thu 160.000 Ä‘á»“ng, phÃ­ 1.600 Ä‘á»“ng, vá» ngÃ¢n hÃ ng 155.400 Ä‘á»“ng thÃ¬ chÃªnh 3.000 Ä‘á»“ng.
4. **estimated_margin_vnd** láº¥y hÃ³a Ä‘Æ¡n rÃ²ng trá»« chi phÃ­ Ä‘iá»‡n Ä‘áº§u vÃ o, phÃ­ vÃ  chi phÃ­ chung. Máº«u dÃ¹ng giÃ¡ mua 2.500 Ä‘á»“ng/kWh, phÃ­ 1% vÃ  chi phÃ­ chung 200.000 Ä‘á»“ng má»—i tráº¡m má»—i ngÃ y. ÄÃ¢y lÃ  phÃ©p tÃ­nh quáº£n trá»‹ giáº£ láº­p, chÆ°a xá»­ lÃ½ thuáº¿ hoáº·c Ä‘á»™ trá»… Ä‘á»‘i soÃ¡t ngÃ¢n hÃ ng.

## BÃ i táº­p tá»± kiá»ƒm tra

- DÃ¹ng output/payment_reconciliation.csv tÃ¬m táº¥t cáº£ phiÃªn cÃ³ attempts lá»›n hÆ¡n 1. So sÃ¡nh sá»‘ tiá»n thá»±c thu vá»›i hÃ³a Ä‘Æ¡n, khÃ´ng cá»™ng giao dá»‹ch tháº¥t báº¡i.
- So sÃ¡nh tá»· lá»‡ toÃ n máº¡ng báº±ng 105 chia 1.000 vá»›i trung bÃ¬nh Ä‘Æ¡n giáº£n cá»§a ba tá»· lá»‡. Giáº£i thÃ­ch vÃ¬ sao pháº£i dÃ¹ng trá»ng sá»‘ Ä‘iá»‡n Ä‘áº§u vÃ o.
- Thá»­ bá»• sung CSV ná»™i bá»™ cÃ²n thiáº¿u theo CHAY_NHE.md. Giá»¯ nguyÃªn dá»¯ liá»‡u nguá»“n báº±ng --existing.
- Cháº¡y python benchmark.py Ä‘á»ƒ xem kÃ­ch thÆ°á»›c JSONL thÃ´ vÃ  Parquet Silver. Hai Ä‘á»‹nh dáº¡ng cÃ³ cáº¥u trÃºc khÃ¡c nhau, sá»‘ Ä‘o chá»‰ Ã¡p dá»¥ng bá»™ dá»¯ liá»‡u tá»•ng há»£p nÃ y.

