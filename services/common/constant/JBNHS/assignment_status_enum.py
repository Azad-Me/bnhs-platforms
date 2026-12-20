from enum import Enum


class AssignmentStatus(str, Enum):
    ACTIVE = "active"
    RELEASED = "released"
    EXPIRED = "expired"

    def __init__(self,arg):
        self.label = arg