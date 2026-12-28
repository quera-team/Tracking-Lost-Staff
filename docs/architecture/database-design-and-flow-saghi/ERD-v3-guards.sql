-- V3 | PostgreSQL, after the tables and composite foreign keys in ERD-v3.dbml.
-- Run once on a clean schema in a transaction managed by Alembic or psql -1.
-- This is supplemental DDL, not a stand-alone database or a V2 upgrade script.
CREATE UNIQUE INDEX one_active_item ON reservations (found_item_id) WHERE status = 'ACTIVE';
CREATE UNIQUE INDEX one_open_assignment ON case_assignments (case_id) WHERE ended_at IS NULL;
-- One case per object also implies UNIQUE deliveries.case_id and closure on delivery.
CREATE UNIQUE INDEX one_active_case ON reservations (case_id) WHERE status = 'ACTIVE';
CREATE UNIQUE INDEX one_live_reply ON model_runs (question_id) WHERE purpose = 'CHAT' AND state IN ('PENDING','STREAMING');
CREATE UNIQUE INDEX one_current_summary ON case_summaries (case_id) WHERE is_current;
CREATE UNIQUE INDEX one_final_event ON reservation_events (reservation_id) WHERE event_type IN ('CANCELLED','COMPLETED');

-- Application still locks roots (sorted by UUID), then cases, then reservations.
-- A root must be available first. INSERT the reservation before setting RESERVED.
CREATE FUNCTION lf_reservation_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
  item_row found_items%ROWTYPE;
  case_row cases%ROWTYPE;
BEGIN
  IF TG_OP = 'UPDATE' THEN
    IF (NEW.id, NEW.case_id, NEW.found_item_id, NEW.reserved_by_operator_id, NEW.reserved_at)
       IS DISTINCT FROM (OLD.id, OLD.case_id, OLD.found_item_id, OLD.reserved_by_operator_id, OLD.reserved_at)
       OR OLD.status <> 'ACTIVE' THEN
      RAISE EXCEPTION 'Immutable reservation history' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
  END IF;
  SELECT * INTO STRICT item_row FROM found_items WHERE id = NEW.found_item_id FOR UPDATE;
  SELECT * INTO STRICT case_row FROM cases WHERE id = NEW.case_id FOR UPDATE;
  IF NEW.status <> 'ACTIVE' OR item_row.status <> 'AVAILABLE'
     OR item_row.merged_into IS NOT NULL OR item_row.review_required
     OR case_row.status <> 'IN_PROGRESS'
     OR case_row.current_operator_id IS DISTINCT FROM NEW.reserved_by_operator_id THEN
    RAISE EXCEPTION 'Unavailable, unreviewed, merged or unauthorized reservation' USING ERRCODE = '23514';
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER lf_reserve BEFORE INSERT OR UPDATE ON reservations
FOR EACH ROW EXECUTE FUNCTION lf_reservation_guard();

-- Keep retired IDs retired. A delivered item cannot silently become available.
CREATE FUNCTION lf_root_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP='INSERT' THEN
    IF NEW.status <> 'AVAILABLE' THEN RAISE EXCEPTION 'Create an available item first' USING ERRCODE = '23514'; END IF;
    RETURN NEW;
  END IF;
  IF OLD.status IN ('MERGED','DELIVERED') AND
     (OLD.status, OLD.merged_into) IS DISTINCT FROM (NEW.status, NEW.merged_into) THEN
    RAISE EXCEPTION 'Cannot reactivate retired item' USING ERRCODE = '23514';
  END IF;
  IF NEW.status = 'MERGED' AND OLD.status <> 'MERGED' THEN
    PERFORM 1 FROM found_items WHERE id = NEW.merged_into AND status IN ('AVAILABLE','RESERVED') FOR UPDATE;
    IF NOT FOUND OR OLD.status <> 'AVAILABLE' THEN
      RAISE EXCEPTION 'Merge needs a free source and a live root' USING ERRCODE = '23514';
    END IF;
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER lf_merge BEFORE INSERT OR UPDATE ON found_items
FOR EACH ROW EXECUTE FUNCTION lf_root_guard();

-- Check final state at commit, not the intermediate state during a transfer/close.
-- IDs and links are immutable in the service. Check both old and new parents.
CREATE FUNCTION lf_consistency() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
  changes jsonb[] := ARRAY[]::jsonb[];
  j jsonb;
  cid uuid;
  iid uuid;
  rid uuid;
  c cases%ROWTYPE;
  f found_items%ROWTYPE;
  r reservations%ROWTYPE;
  op uuid;
BEGIN
  IF TG_OP <> 'INSERT' THEN changes := array_append(changes,to_jsonb(OLD)); END IF;
  IF TG_OP <> 'DELETE' THEN changes := array_append(changes,to_jsonb(NEW)); END IF;
  FOREACH j IN ARRAY changes LOOP
    cid := (CASE WHEN TG_TABLE_NAME='cases' THEN j->>'id' ELSE j->>'case_id' END)::uuid;
    iid := (CASE WHEN TG_TABLE_NAME='found_items' THEN j->>'id' ELSE j->>'found_item_id' END)::uuid;
    rid := (CASE WHEN TG_TABLE_NAME='reservations' THEN j->>'id' ELSE j->>'reservation_id' END)::uuid;
    IF cid IS NOT NULL THEN
      SELECT * INTO c FROM cases WHERE id=cid;
      IF FOUND THEN
        SELECT operator_id INTO op FROM case_assignments WHERE case_id=cid AND ended_at IS NULL;
        IF c.current_operator_id IS DISTINCT FROM op OR
          (c.status <> 'IN_PROGRESS' AND EXISTS (SELECT 1 FROM reservations WHERE case_id=cid AND status='ACTIVE')) OR
          ((c.closure_type IS NOT DISTINCT FROM 'DELIVERED') <> (EXISTS (SELECT 1 FROM deliveries WHERE case_id=cid))) THEN
          RAISE EXCEPTION 'Inconsistent case or assignment' USING ERRCODE = '23514';
        END IF;
      END IF;
    END IF;
    IF iid IS NOT NULL THEN
      SELECT * INTO f FROM found_items WHERE id=iid;
      IF FOUND THEN
        IF ((f.status='RESERVED') <> (EXISTS (SELECT 1 FROM reservations WHERE found_item_id=iid AND status='ACTIVE')))
          OR ((f.status='DELIVERED') <> (EXISTS (SELECT 1 FROM deliveries WHERE found_item_id=iid))) THEN
          RAISE EXCEPTION 'Inconsistent item state' USING ERRCODE = '23514';
        END IF;
      END IF;
    END IF;
    IF rid IS NOT NULL THEN
      SELECT * INTO r FROM reservations WHERE id=rid;
      IF FOUND THEN
        IF ((r.status='COMPLETED') <> (EXISTS (SELECT 1 FROM deliveries WHERE reservation_id=rid)))
          OR NOT EXISTS (SELECT 1 FROM reservation_events WHERE reservation_id=rid AND event_type='RESERVED')
          OR ((r.status='CANCELLED') <> (EXISTS (SELECT 1 FROM reservation_events WHERE reservation_id=rid AND event_type='CANCELLED')))
          OR ((r.status='COMPLETED') <> (EXISTS (SELECT 1 FROM reservation_events WHERE reservation_id=rid AND event_type='COMPLETED'))) THEN
          RAISE EXCEPTION 'Inconsistent reservation history' USING ERRCODE = '23514';
        END IF;
      END IF;
    END IF;
  END LOOP;
  RETURN NULL;
END;
$$;
CREATE CONSTRAINT TRIGGER lf_check_cases
AFTER INSERT OR UPDATE OR DELETE ON cases DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION lf_consistency();
CREATE CONSTRAINT TRIGGER lf_check_case_assignments
AFTER INSERT OR UPDATE OR DELETE ON case_assignments DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION lf_consistency();
CREATE CONSTRAINT TRIGGER lf_check_found_items
AFTER INSERT OR UPDATE OR DELETE ON found_items DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION lf_consistency();
CREATE CONSTRAINT TRIGGER lf_check_reservations
AFTER INSERT OR UPDATE OR DELETE ON reservations DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION lf_consistency();
CREATE CONSTRAINT TRIGGER lf_check_deliveries
AFTER INSERT OR UPDATE OR DELETE ON deliveries DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION lf_consistency();
CREATE CONSTRAINT TRIGGER lf_check_reservation_events
AFTER INSERT OR UPDATE OR DELETE ON reservation_events DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION lf_consistency();

CREATE FUNCTION lf_history_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'History is append-only' USING ERRCODE = '23514';
END;
$$;
CREATE TRIGGER lf_keep_case_events BEFORE UPDATE OR DELETE ON case_events
FOR EACH ROW EXECUTE FUNCTION lf_history_guard();
CREATE TRIGGER lf_keep_reservation_events BEFORE UPDATE OR DELETE ON reservation_events
FOR EACH ROW EXECUTE FUNCTION lf_history_guard();
CREATE TRIGGER lf_keep_deliveries BEFORE UPDATE OR DELETE ON deliveries
FOR EACH ROW EXECUTE FUNCTION lf_history_guard();
CREATE TRIGGER lf_keep_reservations BEFORE DELETE ON reservations
FOR EACH ROW EXECUTE FUNCTION lf_history_guard();
