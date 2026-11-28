from enum import Enum
from services.common import InvalidEnumException

class EntitiesEnum(str, Enum):
    SPECIES = "SPECIES"
    PERSON = "PERSON"
    TITLE_AUTHOR_DATE = "TITLE/AUTHOR/DATE"

    def __init__(self,arg):
        self.label = arg

    @classmethod
    def get_entity_list(cls):
        return [i.label for i in cls]

    @classmethod
    def from_label(cls,label):
        for item in cls:
            if item.label == label:
                return item

        raise InvalidEnumException(f"Invalid value: {label} for EntitiesEnum")