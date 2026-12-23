CREATE SCHEMA IF NOT EXISTS dw;
CREATE TABLE IF NOT EXISTS dw.dim_station(
    station_id text PRIMARY KEY, station_name text NOT NULL, city text NOT NULL
);
CREATE TABLE IF NOT EXISTS dw.dim_date(
    report_date date PRIMARY KEY,
    month_number int GENERATED ALWAYS AS (extract(month FROM report_date)::int) STORED,
    year_number int GENERATED ALWAYS AS (extract(year FROM report_date)::int) STORED
);
CREATE TABLE IF NOT EXISTS dw.fact_daily_energy(
    report_date date REFERENCES dw.dim_date, station_id text REFERENCES dw.dim_station,
    scenario text CHECK(scenario IN ('clean','dirty')),
    input_kwh numeric, charging_kwh numeric, internal_kwh numeric,
    difference_kwh numeric, difference_pct numeric, alert_status text NOT NULL,
    sessions int NOT NULL, duplicates int NOT NULL, missing_ticks int NOT NULL,
    processed_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY(report_date,station_id,scenario)
);
CREATE OR REPLACE VIEW dw.daily_report AS
SELECT f.*, s.station_name, s.city FROM dw.fact_daily_energy f JOIN dw.dim_station s USING(station_id);
CREATE OR REPLACE VIEW dw.needs_review AS
SELECT * FROM dw.daily_report WHERE alert_status <> 'OK' OR duplicates>0;
