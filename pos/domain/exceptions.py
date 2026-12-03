# custom errors for our pos app so we know exactly what broke


class PosError(Exception):
    # base error for everything in pos
    pass


class TenderShortError(PosError, ValueError):
    # customer didnt pay enough money (R-08)
    pass


class OfflineLimitError(PosError, PermissionError):
    # till stayed offline past 5000 txns or 4 hrs (R-05)
    pass


class ApprovalRequiredError(PosError, PermissionError):
    # need manager pin for discount or return > 1000 or void
    pass


class PciViolationError(PosError, ValueError):
    # someone tried passing a real 16 digit card num instead of token (R-07)
    pass


class ReturnRuleError(PosError, ValueError):
    # return qty too big, expired 30 days, or voided bill (R-03)
    pass


class SyncError(PosError, RuntimeError):
    # network down or server rejected offline batch upload (F-07)
    pass
