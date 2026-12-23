-- Log changes transactionally, including late edits and deletions.
CREATE TABLE IF NOT EXISTS csms.session_outbox (
 change_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 operation text NOT NULL, session_id text NOT NULL, before_data jsonb, after_data jsonb,
 changed_at timestamptz NOT NULL DEFAULT clock_timestamp(), delivered_at timestamptz
);
CREATE OR REPLACE FUNCTION csms.capture_session() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='UPDATE' AND OLD IS NOT DISTINCT FROM NEW THEN RETURN NEW; END IF;
 INSERT INTO csms.session_outbox(operation, session_id,before_data,after_data)
 VALUES(TG_OP,coalesce(NEW.session_id,OLD.session_id),to_jsonb(OLD),to_jsonb(NEW));
 RETURN NULL;
END $$;
CREATE OR REPLACE TRIGGER session_change AFTER INSERT OR UPDATE OR DELETE ON csms.charging_sessions
FOR EACH ROW EXECUTE FUNCTION csms.capture_session();
CREATE INDEX IF NOT EXISTS pending_changes ON csms.session_outbox(change_id) WHERE delivered_at IS NULL;
CREATE INDEX IF NOT EXISTS sessions_by_start ON csms.charging_sessions(start_time);
