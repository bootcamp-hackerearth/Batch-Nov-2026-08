# demo_oop.py - live demo for the OOP & advanced Python presentation
from pos.domain.models import (Transaction, Tender, CardTender, ReferenceTender,
                               TENDER_CLASSES, make_tender)
from pos.till.offline_queue import OfflineQueue
from pos.sync.sync_queue import batches, sync_queue
from pos.decorators import timed, retry


def pause(title):
    input(f"\n=== {title} (press Enter) ===\n")


def demo_dunder():
    t1 = Transaction('a', 'S001', 'T01', 'C01', '2026-12-03')
    t2 = Transaction('a', 'S001', 'T02', 'C09', '2026-12-03')   # same txn_id
    print(t1)                        # __str__
    print("t1 == t2:", t1 == t2)     # __eq__
    


def demo_polymorphism():
    
    # polymorphism: the same call, each class answers in its own way
    cases = [("cash", None), ("card", "tok_123"), ("card", "4111111111111111"),
             ("gift_card", "1234"), ("cheque", None)]
    for method, ref in cases:
        print(method, make_tender("a", 1, method, 100, ref).validate())

    # extensibility: add a new payment method with one class and one entry
    class WalletTender(ReferenceTender):
        METHOD = "wallet"

        def __init__(self, txn_id, seq, amount, reference=None):
            super().__init__(txn_id, seq, "wallet", amount, reference)

    TENDER_CLASSES["wallet"] = WalletTender
    print("wallet", make_tender("a", 1, "wallet", 100, "w-001").validate())
    print("wallet (no reference)", make_tender("a", 1, "wallet", 100).validate())


def demo_decorators():
    @timed
    def add_up(n):
        return sum(range(n))

    print(add_up(1_000_000))
    print(add_up.__name__)           # wraps keeps the real name

    calls = []

    @retry(3)
    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise ConnectionError("network down")
        return "ok"

    print("flaky ->", flaky(), "after", len(calls), "calls")

    # closure proof: the wrapper remembers func and max_attempts
    print(dict(zip(flaky.__code__.co_freevars,
                   (cell.cell_contents for cell in flaky.__closure__))))


def demo_generators():
    q = OfflineQueue(':memory:')
    for i in range(1200):
        q.add(str(i), {"txn_id": str(i)})
    print("queued:", len(q))                       # __len__

    gen = batches(q.get_all())
    print("generator object:", gen)                # nothing computed yet
    for number, batch in enumerate(gen, start=1):
        print(f"batch {number}: {len(batch)} sales")

    def fake_post(batch):
        ids = [t["txn_id"] for t in batch]
        return {"accepted": ids, "duplicates": [], "rejected": []}

    print(sync_queue(q, fake_post))                # @timed and @retry at work


if __name__ == "__main__":
    pause("1. Classes and dunder methods")
    demo_dunder()
    pause("2. Inheritance, super() and polymorphism")
    demo_polymorphism()
    pause("3. Decorators and closures")
    demo_decorators()
    pause("4. Generators")
    demo_generators()