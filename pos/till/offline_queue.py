from datetime import datetime, timezone

from pos.domain.exceptions import OfflineLimitError
from pos.till.json_store import load_json, save_json


class BaseQueue:    # parent class for basic json reading/writing
    def __init__(self, file_path):
        self.file_path=file_path

    def _load(self):
        return load_json(self.file_path)  # read whole list from json file

    def _save(self, items):
        save_json(self.file_path, items)  # overwrite json with new list

    def enqueue(self, item):
        items=self._load()  #loads items list
        items.append(item)  # add item at the end
        self._save(items)   #saves items list


class OfflineQueue(BaseQueue):
    # child class: blocks card/upi after 5000 bills or 4 hrs offline, cash still works
    def __init__(self, file_path="offline_queue.json", max_txns=5000, max_hours=4):
        super().__init__(file_path)  # run BaseQueue init so self.file_path gets set
        self.max_txns=max_txns
        self.max_hours=max_hours

    def is_limit_reached(self, now=None):
        items=self._load()
        if len(items)>=self.max_txns:  # hit 5000 bill count limit
            return True
        if items:
            # check how old 1st queued bill is
            oldest=datetime.fromisoformat(items[0]["queued_at"])
            current=now or datetime.now(timezone.utc)
            if (current-oldest).total_seconds()>=self.max_hours*3600:  # 4 hrs 14400 secs
                return True
        return False

    def enqueue(self, txn_id, payload, methods, now=None):
        # overrides BaseQueue enqueue so it checks offline limits first
        if self.is_limit_reached(now):
            if any(m in ("card", "upi") for m in methods):  # cash still fine even past limit
                raise OfflineLimitError("Offline limit reached, contact store manager")

        item={
            "txn_id": txn_id,
            "payload": payload,
            "queued_at": (now or datetime.now(timezone.utc)).isoformat(),  # save time string for 4 hr check
        }
        super().enqueue(item)  # let BaseQueue append + save it to json

    def get_batch(self, limit=500):
        # grab upto 500 bill dicts to send in 1 sync
        return  [item["payload"] for item in self._load()[:limit]]

    def iter_batches(self, limit=500):
        items=self._load()
        for i in range(0, len(items), limit):
            yield [item["payload"] for item in items[i:i+limit]]

    def remove_synced(self, txn_ids):
        synced=set(txn_ids)  # set makes id lookup fast
        # keep only bills not synced yet
        left=[item for item in self._load() if item["txn_id"] not in synced]
        self._save(left)
