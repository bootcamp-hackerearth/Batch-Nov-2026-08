BATCH_SIZE = 500


def synchronise_transactions(queue):

    results = {
        "synced": 0,
        "failed": 0
    }

    print("\n========== OFFLINE SYNCHRONISATION ==========")
    print("Mode: Local simulation")
    print("Processing pending transactions...\n")

    while True:

        batch = queue.get_pending_batch(BATCH_SIZE)

        if not batch:
            break

        for item in batch:

            txn_id = item["txn_id"]

            print(f"Synchronising: {txn_id}")

            if queue.mark_as_synced(txn_id):
                results["synced"] += 1
                print(f"Successfully synced: {txn_id}")
            else:
                results["failed"] += 1
                print(f"Failed: {txn_id}")

    print("\n========== SYNCHRONISATION RESULT ==========")
    print("Synced:", results["synced"])
    print("Failed:", results["failed"])

    return results








# BATCH_SIZE = 500


# def synchronise_transactions(queue, api_url=None):

#     results = {
#         "synced": 0,
#         "failed": 0
#     }

#     print("\n========== OFFLINE SYNCHRONISATION ==========")
#     print("Mode: Local simulation")
#     print("Processing pending transactions...\n")

#     while True:

#         # Support both queue method names
#         if hasattr(queue, "get_pending_batch"):
#             batch = queue.get_pending_batch(BATCH_SIZE)
#         else:
#             batch = queue.get_batch(BATCH_SIZE)

#         if not batch:
#             break

#         for item in batch:

#             txn_id = item["txn_id"]

#             print(f"Synchronising: {txn_id}")

#             # Simulate successful central acknowledgement
#             if queue.mark_as_synced(txn_id):
#                 results["synced"] += 1
#                 print(f"Successfully synced: {txn_id}")
#             else:
#                 results["failed"] += 1
#                 print(f"Failed: {txn_id}")

#     print("\n========== SYNCHRONISATION RESULT ==========")
#     print("Synced:", results["synced"])
#     print("Failed:", results["failed"])

#     return results





# # import requests


# # API_URL = "http://localhost:8000/api/v1/sync"
# # BATCH_SIZE = 500


# # def synchronise_transactions(queue, api_url=API_URL):

# #     results = {
# #         "synced": 0,
# #         "failed": 0
# #     }

# #     while True:

# #         batch = queue.get_pending_batch(BATCH_SIZE)

# #         if not batch:
# #             break

# #         transactions = [
# #             item["transaction"] for item in batch
# #         ]

# #         try:
# #             response = requests.post(
# #                 api_url,
# #                 json={"transactions": transactions},
# #                 timeout=30
# #             )

# #             response.raise_for_status()

# #         except requests.RequestException:
# #             results["failed"] += len(batch)
# #             break

# #         # Mark transactions as synced only after
# #         # receiving a successful HTTP response.
# #         for item in batch:
# #             if queue.mark_as_synced(item["txn_id"]):
# #                 results["synced"] += 1
# #             else:
# #                 results["failed"] += 1

# #     return results