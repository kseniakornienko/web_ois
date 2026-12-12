"""notify live seat changes in the database transaction

Revision ID: 8a01c4f7d921
Revises: 7222c5e25ea9
Create Date: 2026-12-12 12:00:00
"""

from typing import Sequence, Union

from alembic import op


revision: str = "8a01c4f7d921"
down_revision: Union[str, Sequence[str], None] = "7222c5e25ea9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE FUNCTION notify_event_seats_changed() RETURNS trigger
        LANGUAGE plpgsql AS $$
        DECLARE
            target_id bigint;
            event_status text;
            available bigint;
        BEGIN
            IF TG_TABLE_NAME = 'events' THEN
                target_id := COALESCE(NEW.id, OLD.id);
            ELSE
                target_id := COALESCE(NEW.event_id, OLD.event_id);
            END IF;

            SELECT e.status,
                   CASE
                       WHEN e.status = 'published' THEN e.capacity - COUNT(r.id)
                       ELSE 0
                   END
              INTO event_status, available
              FROM events e
              LEFT JOIN registrations r
                ON r.event_id = e.id AND r.status = 'active'
             WHERE e.id = target_id
             GROUP BY e.id;

            IF event_status IS NOT NULL THEN
                PERFORM pg_notify(
                    'seats',
                    json_build_object(
                        'event_id', target_id,
                        'free_seats', available,
                        'status', event_status
                    )::text
                );
            END IF;
            RETURN COALESCE(NEW, OLD);
        END;
        $$;

        CREATE TRIGGER events_live_seats
        AFTER UPDATE OF capacity, status ON events
        FOR EACH ROW
        WHEN (OLD.capacity IS DISTINCT FROM NEW.capacity OR OLD.status IS DISTINCT FROM NEW.status)
        EXECUTE FUNCTION notify_event_seats_changed();

        CREATE TRIGGER registrations_live_seats_insert
        AFTER INSERT ON registrations
        FOR EACH ROW EXECUTE FUNCTION notify_event_seats_changed();

        CREATE TRIGGER registrations_live_seats_update
        AFTER UPDATE OF status ON registrations
        FOR EACH ROW
        WHEN (OLD.status IS DISTINCT FROM NEW.status)
        EXECUTE FUNCTION notify_event_seats_changed();

        CREATE TRIGGER registrations_live_seats_delete
        AFTER DELETE ON registrations
        FOR EACH ROW EXECUTE FUNCTION notify_event_seats_changed();
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP TRIGGER IF EXISTS registrations_live_seats_delete ON registrations;
        DROP TRIGGER IF EXISTS registrations_live_seats_update ON registrations;
        DROP TRIGGER IF EXISTS registrations_live_seats_insert ON registrations;
        DROP TRIGGER IF EXISTS events_live_seats ON events;
        DROP FUNCTION IF EXISTS notify_event_seats_changed();
        """
    )
