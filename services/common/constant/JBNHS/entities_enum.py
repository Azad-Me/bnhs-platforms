from enum import Enum


class Entities(str, Enum):
    ADMIN = "admin"
    QC_USER = "qc_user"
    PUBLISHER = "publisher"
