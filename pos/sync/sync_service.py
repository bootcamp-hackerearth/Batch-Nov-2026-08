import json
from pathlib import Path
import requests

from pos.domain.exceptions import SyncError


def post_batch(batch, url, timeout=5.0, tries=3):# sends batch over http, tries 3 times if net drops

    if len(batch)>500:
        raise SyncError("batch size cant exceed 500")  # max 500 allowed in 1 sync

    for attempt in range(tries):
        try:
            resp=requests.post(url, json={"transactions": batch}, timeout=timeout)
            resp.raise_for_status()  # fail if server sends 4xx/5xx error
            return dict(resp.json())    
        except requests.RequestException as err:
            if attempt==tries-1:
                raise SyncError(f"sync failed after {tries} tries: {err}") from err


# jsut for saving what accpected or what rejected like logs  
def write_sync_log(log_path, log_data):
    path=Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)  # make folder if missing
    with open(path, "a", encoding="utf-8") as f:  # "a" adds 1 json line at end each time
        f.write(json.dumps(log_data)+"\n")


def sync_offline(queue, url, log_path=None):
    summary={
        "accepted": [], "duplicates": [], "rejected": []
    }
    
    for batch in queue.iter_batches(limit=500):
        result=post_batch(batch, url=url) # take upto 500 waiting bills from json

        accepted=result.get("accepted",[])
        duplicates=result.get("duplicates",[])
        rejected=result.get("rejected",[])

        # delete only accpected + duplicate bills from local file (keep rejected ones)
        queue.remove_synced(accepted + duplicates)
        summary["accepted"].extend(accepted)
        summary["duplicates"].extend(duplicates)
        summary["rejected"].extend(rejected)

        if log_path:
            write_sync_log(log_path, result)  
    return summary# save sync log if path was given