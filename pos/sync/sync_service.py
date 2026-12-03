from functools import wraps
import json
from pathlib import Path
from typing import Any, Callable, Iterator, List, Optional, Set, TypeVar
import requests

from pos.config import Config
from pos.domain.exceptions import SyncError
from pos.sync.dedup import dedup_batch
from pos.till.offline_queue import OfflineQueue

F = TypeVar("F", bound=Callable[..., Any])


# Concept 1 & 4 helper: decorator that retries failed requests up to max_attempts
def retry(max_attempts: int = 3) -> Callable[[F], F]:
    def decorator(fn: F) -> F:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_err: Optional[Exception] = None
            for _ in range(max_attempts):
                try:
                    return fn(*args, **kwargs)
                except SyncError as err:
                    last_err = err
            assert last_err is not None
            raise last_err

        return wrapper  # type: ignore[return-value]

    return decorator


# Generator (W3D3): yields chunks of 500 bills without loading huge lists at once
def iter_batches(items: List[dict[str, Any]], size: int = 500) -> Iterator[List[dict[str, Any]]]:
    for i in range(0, len(items), size):
        yield items[i : i + size]


# Concept 4 (Resilient Requests Client) + Concept 1 (Custom Domain Exception) + Concept 3 (Type Hints)
@retry(max_attempts=3)
def post_batch(
    batch: List[dict[str, Any]],
    url: str = Config.SYNC_URL,
    timeout: float = 5.0,
) -> dict[str, Any]:
    if len(batch) > 500:
        raise SyncError("batch size cant exceed 500")
    try:
        resp = requests.post(url, json={"transactions": batch}, timeout=timeout)
        resp.raise_for_status()
        data: dict[str, Any] = resp.json()
        return data
    except requests.RequestException as err:
        # wrap raw requests error into our custom domain exception
        raise SyncError(f"sync request failed after retries: {err}") from err


# Concept 2 (Context Managers & File I/O): safely append sync result to a log file
def write_sync_log(log_path: str, summary: dict[str, Any]) -> None:
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(summary) + "\n")


def sync_offline(
    queue: OfflineQueue,
    existing_txn_ids: Optional[Set[str]] = None,
    process_fn: Optional[Callable[[dict[str, Any]], None]] = None,
    url: Optional[str] = None,
    log_path: Optional[str] = None,
) -> dict[str, Any]:
    # grab up to 500 queued bills from json file
    batch = queue.get_batch(limit=500)
    if not batch:
        return {"accepted": [], "duplicates": [], "rejected": []}

    # if url is given, send over HTTP using resilient requests client; else run local dedup
    if url is not None:
        result = post_batch(batch, url=url)
    else:
        if existing_txn_ids is None or process_fn is None:
            raise SyncError("need existing_txn_ids and process_fn for local sync")
        result = dedup_batch(batch, existing_txn_ids, process_fn)

    # remove synced + duplicate bills from local offline json queue
    queue.remove_synced(result.get("accepted", []) + result.get("duplicates", []))

    if log_path:
        write_sync_log(log_path, result)

    return result
