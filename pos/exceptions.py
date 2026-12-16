"""Custom exceptions for the POS project.

Business-rule errors carry the rule id and the HTTP status the future API
should answer with (403 = a manager must approve, 422 = invalid request).
"""
from __future__ import annotations

from pos.domain.money import format_paise


class PosError(Exception):
    """Base class for every error the POS code raises on purpose."""

    status_code: int = 400
    rule: str = ""


class LineDiscountLimitExceeded(PosError):
    """R-01: a line discount is above the limit a cashier may give."""

    status_code = 403
    rule = "R-01"

    def __init__(self, line_no: int, pct: float, limit: float) -> None:
        self.line_no = line_no
        self.pct = pct
        self.limit = limit
        super().__init__(
            f"R-01: line {line_no} discount {pct}% is above the {limit}% limit; "
            "manager approval required"
        )


class TotalDiscountLimitExceeded(PosError):
    """R-02: the total discount is above the limit a cashier may give."""

    status_code = 403
    rule = "R-02"

    def __init__(self, discount_total: int, subtotal: int, limit: float) -> None:
        self.discount_total = discount_total
        self.subtotal = subtotal
        self.limit = limit
        super().__init__(
            f"R-02: total discount {format_paise(discount_total)} is above {limit}% "
            f"of the subtotal {format_paise(subtotal)}; manager approval required"
        )


class ReturnWindowExpired(PosError):
    """R-03: the sale is older than the return window."""

    status_code = 422
    rule = "R-03"

    def __init__(self, days: int, limit: int) -> None:
        self.days = days
        self.limit = limit
        super().__init__(
            f"R-03: the sale is {days} days old; returns are allowed within {limit} days"
        )


class DataFileError(PosError):
    """A data file is missing, cannot be written, or has bad content."""

    status_code = 500


class ApiError(PosError):
    """The remote service rejected the request or sent an unusable answer."""

    status_code = 502

    def __init__(self, message: str, http_status: int | None = None) -> None:
        self.http_status = http_status
        super().__init__(message)


class ApiTimeout(ApiError):
    """The remote service did not answer in time."""

    status_code = 504


class ApiUnavailable(ApiError):
    """The remote service cannot be reached, or has a server-side problem."""

    status_code = 503
    
class RequestError(PosError):
    """The API cannot accept a request. It carries the HTTP status to answer with."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        self.status_code = status_code
        super().__init__(message)