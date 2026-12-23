select f.report_date, f.scenario, f.station_id, s.station_name, s.city,
       f.input_kwh, f.charging_kwh, f.internal_kwh, f.difference_kwh, f.difference_pct,
       f.alert_status, f.sessions, f.duplicates, f.missing_ticks, f.processed_at,
       f.difference_kwh is not null as measurable
from {{ source('warehouse','fact_daily_energy') }} f
join {{ source('warehouse','dim_station') }} s using (station_id)
