# W6D3 – Accessibility & HTML Review – RET-CP-02 Project Task (S3-T09)

## Objective
Implemented the receipt return action in the RetailGrid POS Central application as part of the Accessibility & HTML Review project task.

## Work Completed

- Added action buttons to initiate receipt returns for transactions.
- Connected the return action to the backend API endpoint `POST /api/v1/transactions/{txn_id}/returns`.
- Added a confirmation prompt before submitting a return request.
- Used JavaScript `fetch()` to send the return request to the backend.
- Displayed status messages to indicate whether the return was successful or failed.
- Reviewed the HTML structure and ensured the action buttons were clearly labelled and usable.

## Outcome

The Returns functionality allows users to initiate a receipt return from the POS application, confirm the action, and receive feedback based on the API response.