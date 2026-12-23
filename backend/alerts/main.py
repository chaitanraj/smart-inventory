import psycopg
from sqlalchemy import func, select, text

from alerts.service import check_all, check_stock
from shared.db import PSYCOPG_URL, SessionLocal
from shared.models import Alert


def run_check(check, *args):
    with SessionLocal() as db:
        if check(db, *args):
            db.execute(text("SELECT pg_notify('alerts_changed', '')"))
        db.commit()


def main():
    run_check(check_all)
    with SessionLocal() as db:
        open_alerts = db.scalar(select(func.count(Alert.id)).where(Alert.status == "OPEN"))
    print(f"Open alerts: {open_alerts}")

    conn = psycopg.connect(PSYCOPG_URL, autocommit=True)
    conn.execute("LISTEN stock_changed")
    while True:
        got_message = False
        for notify in conn.notifies(timeout=60):
            got_message = True
            run_check(check_stock, int(notify.payload))
        if not got_message:
            run_check(check_all)


if __name__ == "__main__":
    main()
