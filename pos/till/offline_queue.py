from datetime import datetime , timezone, timedelta
import json
from pathlib import Path
from typing import List


class BaseQueue:

    def __init__(self, file_path:str= "offline_queue.json"):
        self.file_path=Path(file_path)
    
    def _load(self):
        if not self.file_path.exists():
            return []
        return json.loads(self.file_path.read_text(encoding='utf-8'))


    def _save(self,items):
        self.file_path.write_text(json.dumps(items,indent=2))

    def append_and_put_back(self, item):
        items=self._load()
        items.append(item)
        self._save(items)


class OfflineQueue(BaseQueue):
    def __init__(self, filepath:str="offline_queue.json", max_tranx:int=5000, max_hours:int=4):
        super().__init__(filepath)
        self.max_tranx=max_tranx
        self.max_hours=max_hours

    def check_limit_reach(self):
        items=self._load()

        oldest_trans=datetime.fromisoformat(items[0]['queued_at'])
        current_trans=datetime.now(timezone.utc)
        
        if len(items)>self.max_tranx or (current_trans-oldest_trans).total_seconds() >= self.max_hours*3600:
            
            return True
        
        return False


    def append_and_put_back(self, txn_id: str, payload:dict, tender_methods:List[str], now:datetime =None):
        if self.check_limit_reach(now):
            if any(m in ('card','upi') for m in tender_methods):
                raise PermissionError('offline limit reached contact store manager')
            
            entry={
                "txn_id": txn_id,
                "payload": payload,
                "queued_at":(now or datetime.now(timezone.utc)).isoformat()
            }
            super().append_and_put_back(entry)

    def get_batch(self,limit: int =500):
        return [item['payload'] for item in self._load()[:limit]]

    def remove_synced(self, txn_ids :List[str]):
        synced=set(txn_ids)
        remaining=[item for item in self._loads() if item["txn_id"] not in synced]
        self._save(remaining)




