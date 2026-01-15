import os
import threading
import time
from datetime import datetime
from typing import Optional

from sqlmodel import select
from sqlalchemy import text

from api.db import get_session, engine
from api.models.tenant import Tenant
from api.models.user import User
from api.core.audit import log_action
from api.core.emailer import send_email


def _run_scheduled_reports_once():
    # Generate a trivial "daily report" per tenant and log it
    with next_session() as session:
        tenants = session.exec(select(Tenant).order_by(Tenant.id)).all()
        for t in tenants:
            # set tenant context so RLS WITH CHECK passes
            session.exec(select(1))
            session.execute(text(f"SET LOCAL app.tenant_id = {t.id}"))
            # Log scheduled report event
            entry = log_action(
                session,
                tenant_id=t.id,
                user_id=None,
                action="scheduled_report",
                entity_type="tenant",
                entity_id=t.id,
                meta={"generated_at": datetime.utcnow().isoformat()},
            )
        session.commit()


class next_session:
    # Utility context manager using app's engine
    def __enter__(self):
        from sqlmodel import Session
        self.sess = Session(engine)
        return self.sess

    def __exit__(self, exc_type, exc, tb):
        self.sess.close()


def scheduler_loop(stop_event: threading.Event, interval_seconds: int):
    while not stop_event.is_set():
        try:
            _run_scheduled_reports_once()
        except Exception as e:
            # don't crash the loop
            print(f"[jobs] scheduled_reports error: {e}")
        stop_event.wait(interval_seconds)


_thread: Optional[threading.Thread] = None
_stop_event: Optional[threading.Event] = None


def start_scheduler():
    global _thread, _stop_event
    if _thread and _thread.is_alive():
        return
    enabled = os.getenv("START_SCHEDULER", "true").lower() not in {"0", "false", "no"}
    if not enabled:
        print("[jobs] Scheduler disabled via START_SCHEDULER")
        return
    _stop_event = threading.Event()
    interval = int(os.getenv("SCHEDULE_INTERVAL_SECONDS", "3600"))
    _thread = threading.Thread(target=scheduler_loop, args=(_stop_event, interval), daemon=True)
    _thread.start()
    print(f"[jobs] Scheduler started (interval={interval}s)")


def stop_scheduler():
    global _stop_event
    if _stop_event:
        _stop_event.set()
        _stop_event = None
