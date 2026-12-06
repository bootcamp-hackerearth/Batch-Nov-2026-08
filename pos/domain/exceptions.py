#custom pos errors so we know exact reason when smthing fails


class PosError(Exception):
    #parent error so we can catch all pos errors together
    pass


class TenderShortError(PosError):
    #customer didnt pay full amt
    pass


class OfflineLimitError(PosError):
    #offline too long or too many bills queued
    pass


class ApprovalRequiredError(PosError):
    #need manager pin for this
    pass


class PciViolationError(PosError):
    #cant take real 16 digit card num, only token
    pass


class ReturnRuleError(PosError):
    #return qty wrong, >30 days, or voided bill
    pass


class SyncError(PosError):
    #net down or server rejected the batch
    pass
