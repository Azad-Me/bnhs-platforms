
class PageNotFoundError(LookupError):
    pass

class NoEntityList(LookupError):
    pass



class PageAssetUnavailableError(RuntimeError):
    pass


class PageAssetFormatError(RuntimeError):
    pass


class RevisionConflictError(ValueError):
    pass


class RevisionClaimRequiredError(ValueError):
    pass


class RevisionNotEditableError(ValueError):
    pass

class PageNotClamedError(ValueError):
    pass


class InvalidEnumException(Exception):
    """Invalid enum exception"""
    pass

class PageClaimNotFound(Exception):
    pass