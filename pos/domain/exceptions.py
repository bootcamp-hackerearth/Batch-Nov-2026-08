class PosError(Exception):
    """Base exception for POS domain errors."""


class TenderShortError(PosError):
    """Raised when sum(tenders) < grand_total (R-08)."""


class OfflineLimitError(PosError):
    """Raised when offline queue reaches 5,000 txns or 4 hours (R-05)."""


class ApprovalRequiredError(PosError):
    """Raised when manager PIN/approval is required (R-01, R-02, R-04)."""


class PciViolationError(PosError):
    """Raised if a full card number is passed instead of a gateway token (R-07)."""