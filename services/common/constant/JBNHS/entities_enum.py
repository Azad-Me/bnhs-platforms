from enum import Enum


class Entities(str, Enum):
    SPECIES = "SPECIES"
    PERSON = "PERSON"
    TITLE_AUTHOR_DATE = "TITLE/AUTHOR/DATE"

    def __init__(self,arg):
        self.label = arg

    @classmethod
    def get_entity_list(cls):
        return [i.label for i in cls]