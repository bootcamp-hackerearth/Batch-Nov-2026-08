# Local offline queue (F-06, R-05).

import json
import sqlite3
from datetime import datetime, timedelta
from pos import config

OFFLINE_MESSAGE = "Offline limit reached, contact store manager"


class OfflineQueue:
    def __init__(self, db_path="till_queue.db"):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS queue ("
            "txn_id TEXT PRIMARY KEY, payload TEXT, queued_at TEXT)")
        self.conn.commit()

    def add(self, txn_id, payload, now=None):
        """Save a completed sale (payload is a dict) in the queue."""
        now = now or datetime.now()
        self.conn.execute(
            "INSERT INTO queue (txn_id, payload, queued_at) VALUES (?, ?, ?)",
            (txn_id, json.dumps(payload), now.isoformat()))
        self.conn.commit()

    def count(self):
        return self.conn.execute("SELECT COUNT(*) FROM queue").fetchone()[0]

    def limit_reached(self, now=None):
        """True if the queue has 5000 transactions or has been offline 4 hours."""
        now = now or datetime.now()
        if self.count() >= config.OFFLINE_MAX_TXNS:
            return True
        oldest = self.conn.execute("SELECT MIN(queued_at) FROM queue").fetchone()[0]
        if oldest is None:
            return False
        offline_for = now - datetime.fromisoformat(oldest)
        return offline_for >= timedelta(hours=config.OFFLINE_MAX_HOURS)

    def check_tenders(self, tenders, now=None):
        """Return the offline message if a card or UPI tender is not allowed."""
        if self.limit_reached(now):
            for tender in tenders:
                if tender.method in ("card", "upi"):
                    return OFFLINE_MESSAGE
        return None

    def __len__(self):
        return self.count()

    def __iter__(self):
        """Generator: stream queued sales one at a time, oldest first."""
        cursor = self.conn.execute("SELECT payload FROM queue ORDER BY queued_at")
        for row in cursor:
            yield json.loads(row[0])

    def get_all(self):
        return list(self)

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    def remove(self, txn_ids):
        """Delete sales that the server has confirmed."""
        for txn_id in txn_ids:
            self.conn.execute("DELETE FROM queue WHERE txn_id = ?", (txn_id,))
        self.conn.commit()