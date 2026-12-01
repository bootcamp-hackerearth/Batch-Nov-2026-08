
from pos.domain.models import Transaction, TransactionLine, Tender
from pos.sync.offline_queue import (
    create_offline_queue,
    store_offline_transaction,
)


def process_completed_transaction(
    transaction: Transaction,
    lines: list[TransactionLine],
    tenders: list[Tender],
    central_service_available: bool,
    send_to_central,
    db_path=None,
) -> str:
    """
    Send a completed transaction centrally when online.
    Store it locally when the central service is unavailable.
    """

    if central_service_available:
        send_to_central(transaction, lines, tenders)
        return "sent_to_central"

    if db_path is None:
        create_offline_queue()
        store_offline_transaction(transaction, lines, tenders)
    else:
        create_offline_queue(db_path)
        store_offline_transaction(
            transaction, lines, tenders, db_path
        )

    return "stored_offline"

    
