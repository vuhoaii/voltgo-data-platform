-- Máy đo và thời điểm trong ngày đều được chuẩn hoá sang UTC trong DuckDB.
-- v_start là nửa đêm giờ Việt Nam. Tệp gốc còn nguyên trong Bronze.
CREATE TEMP TABLE meter_rank AS
SELECT *, row_number() OVER (PARTITION BY event_id ORDER BY timestamp, meter_kwh) AS rn,
       count(DISTINCT (station_id, meter_id, timestamp, meter_kwh)) OVER (PARTITION BY event_id)>1 AS conflict
FROM raw_meter;

CREATE TEMP TABLE meter AS
SELECT station_id, event_id, meter_id, timestamp AS measured_at, meter_kwh,
       conflict, status, lag(meter_kwh) OVER (PARTITION BY station_id ORDER BY timestamp,event_id) AS previous
FROM meter_rank WHERE rn=1;

CREATE TEMP TABLE sessions AS
SELECT c.station_id, s.*
FROM raw_charging_sessions s
JOIN raw_charging_ports p USING(port_id)
JOIN raw_chargers c USING(charger_id)
WHERE s.end_time > getvariable('v_start') AND s.start_time < getvariable('v_end');

CREATE TEMP TABLE internal_load AS
SELECT * FROM raw_internal WHERE record_date = getvariable('v_day');

-- Chỉ tổng hợp sau khi xác định quan hệ trạm, trụ, cổng, phiên.
-- Không ghép trực tiếp 8.641 mốc công tơ vào từng phiên.
CREATE TEMP TABLE station_day AS
WITH m AS (
    SELECT station_id,
           max(meter_kwh) FILTER (WHERE measured_at = getvariable('v_start')) AS opening,
           max(meter_kwh) FILTER (WHERE measured_at = getvariable('v_end')) AS closing,
           count(DISTINCT measured_at) AS ticks,
           count(*) <> count(DISTINCT measured_at) OR count(DISTINCT meter_id)<>1
           OR bool_or(conflict OR meter_kwh < previous OR meter_kwh<0 OR status <> 'ONLINE'
                   OR measured_at NOT BETWEEN getvariable('v_start') AND getvariable('v_end')
                   OR epoch_us(measured_at)%10000000 <> 0) AS bad
    FROM meter GROUP BY station_id
), dup AS (
    SELECT station_id, count(*) FILTER (WHERE rn>1) AS duplicates
    FROM meter_rank GROUP BY station_id
), s AS (
    SELECT station_id, count(*) AS session_count, sum(energy_kwh) AS charged,
           bool_or(start_time < getvariable('v_start') OR end_time>getvariable('v_end')
                    OR energy_kwh<0 OR end_time<=start_time) OR count(*)<>count(DISTINCT session_id) AS bad
    FROM sessions WHERE status='COMPLETED' GROUP BY station_id
), i AS (
    SELECT station_id, CASE WHEN count(*)=4 AND count(DISTINCT device_type)=4
        AND bool_and(device_type IN ('AIR_CONDITIONER','CAMERA','LIGHTING','COMPUTER'))
        AND min(energy_kwh)>=0 THEN sum(energy_kwh) END AS internal_kwh
    FROM internal_load GROUP BY station_id
)
SELECT getvariable('v_day') AS report_date, st.station_id, st.station_name,
    m.closing-m.opening AS input_kwh,
    CASE WHEN NOT s.bad THEN s.charged END AS charging_kwh, i.internal_kwh,
    coalesce(s.session_count,0) AS sessions, coalesce(dup.duplicates,0) AS duplicates,
    greatest(8641-coalesce(m.ticks,0),0) AS missing_ticks,
    CASE WHEN m.opening IS NULL OR m.closing IS NULL THEN 'MISSING_BOUNDARY'
         WHEN m.bad OR m.closing<=m.opening THEN 'CHECK_METER'
         WHEN m.ticks<>8641 THEN 'MISSING_TICKS'
         WHEN i.internal_kwh IS NULL THEN 'MISSING_INTERNAL'
         WHEN s.charged IS NULL OR s.bad THEN 'CHECK_SESSIONS' END AS issue
FROM raw_stations st LEFT JOIN m USING(station_id) LEFT JOIN dup USING(station_id)
LEFT JOIN s USING(station_id) LEFT JOIN i USING(station_id);

CREATE TEMP TABLE gold AS
WITH calculated AS (
    SELECT *, CASE WHEN issue IS NULL THEN input_kwh-charging_kwh-internal_kwh END AS difference_kwh
    FROM station_day
)
SELECT report_date,station_id,station_name,input_kwh,charging_kwh,internal_kwh,difference_kwh,
    round(100*difference_kwh/nullif(input_kwh,0),2) AS difference_pct,
    CASE WHEN issue IS NOT NULL THEN issue WHEN difference_kwh<0 THEN 'NEGATIVE'
         WHEN 100*difference_kwh>5*input_kwh THEN 'ALERT' ELSE 'OK' END AS alert_status,
    sessions,duplicates,missing_ticks
FROM calculated ORDER BY station_id;
