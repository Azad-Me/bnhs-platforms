from enum import Enum


class QCState(str, Enum):
    UNVERIFIED = "not_started"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "ready_for_review"
    NEEDS_CHANGES = "needs_changes"
    COMPLETED = "completed"

    def __init__(self,arg):
        self.label = arg
