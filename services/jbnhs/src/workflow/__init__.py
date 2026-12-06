"""Page review workflow API module."""

from .api import router
from .submit.service import submit_page_for_review 

__all__ = ["router"]
