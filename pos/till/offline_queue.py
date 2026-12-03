from datetime import datetime, timezone
from typing import Any, List, Optional

from pos.domain.exceptions import OfflineLimitError
from pos.till.json_store import load_json, save_json


class BaseQueue:
    # parent queue that handles reading & writing json file
    def __init__(self, file_path: str = "offline_queue.json") -> None:
        self.file_path = file_path

    def _load(self) -> List[dict[str, Any]]:
        data = load_json(self.file_path, default=[])
        return list(data)

    def _save(self, items: List[dict[str, Any]]) -> None:
        save_json(self.file_path, items)

    def enqueue(self, item: dict[str, Any]) -> None:
        items = self._load()
        items.append(item)
        self._save(items)


class OfflineQueue(BaseQueue):
    # child class overriding enqueue to enforce F-06 and R-05 offline rules
    def __init__(
        self,
        file_path: str = "offline_queue.json",
        max_txns: int = 5000,
        max_hours: int = 4,
    ) -> None:
        super().__init__(file_path)
        self.max_txns = max_txns
        self.max_hours = max_hours

    def is_limit_reached(self, now: Optional[datetime] = None) -> bool:
        items = self._load()
        if len(items) >= self.max_txns:
            return True
        if items:
            oldest = datetime.fromisoformat(items[0]["queued_at"])
            current = now or datetime.now(timezone.utc)
            if (current - oldest).total_seconds() >= self.max_hours * 3600:
                return True
        return False

    def enqueue(  # type: ignore[override]
        self,
        txn_id: str,
        payload: dict[str, Any],
        tender_methods: List[str],
        now: Optional[datetime] = None,
    ) -> None:
        # if limit reached, block card & upi but cash is still ok (T-06)
        if self.is_limit_reached(now):
            if any(m in ("card", "upi") for m in tender_methods):
                raise OfflineLimitError("Offline limit reached, contact store manager")

        entry: dict[str, Any] = {
            "txn_id": txn_id,
            "payload": payload,
            "queued_at": (now or datetime.now(timezone.utc)).isoformat(),
        }
        super().enqueue(entry)

    def get_batch(self, limit: int = 500) -> List[dict[str, Any]]:
        return [item["payload"] for item in self._load()[:limit]]

    def remove_synced(self, txn_ids: List[str]) -> None:
        synced = set(txn_ids)
        remaining = [item for item in self._load() if item["txn_id"] not in synced]
        self._save(remaining)
