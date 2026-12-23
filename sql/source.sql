CREATE SCHEMA IF NOT EXISTS csms;
CREATE TABLE IF NOT EXISTS csms.stations (
    station_id text PRIMARY KEY, station_name text NOT NULL,
    city text NOT NULL, status text NOT NULL
);
CREATE TABLE IF NOT EXISTS csms.chargers (
    charger_id text PRIMARY KEY, station_id text NOT NULL REFERENCES csms.stations,
    power_kw numeric NOT NULL CHECK (power_kw > 0), charger_type text NOT NULL
);
CREATE TABLE IF NOT EXISTS csms.charging_ports (
    port_id text PRIMARY KEY, charger_id text NOT NULL REFERENCES csms.chargers,
    status text NOT NULL
);
CREATE TABLE IF NOT EXISTS csms.charging_sessions (
    session_id text PRIMARY KEY, port_id text NOT NULL REFERENCES csms.charging_ports,
    start_time timestamptz NOT NULL, end_time timestamptz NOT NULL,
    energy_kwh numeric(14,3) NOT NULL CHECK (energy_kwh >= 0),
    status text NOT NULL, CHECK(end_time > start_time)
);
