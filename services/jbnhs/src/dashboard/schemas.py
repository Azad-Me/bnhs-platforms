from pydantic import BaseModel
from datetime import date, datetime


class DashboardSummary(BaseModel):
    volume_count: int
    issue_count: int
    page_count: int
    completed_page_count: int
    in_review_page_count: int
    unverified_page_count: int
    completion_percent: float

class WeeklyCompletion(BaseModel):
    week_start: date
    completed_pages: int


class WeeklyCompletionResponse(BaseModel):
    weeks: list[WeeklyCompletion]

class QCUserStats(BaseModel):
    user_id: int
    name: str
    completed_pages: int
    in_review_pages: int
    sent_back_pages: int
    in_progress_pages: int
    last_active: datetime | None

class RecentActivity(BaseModel):
    review_id: int
    user_id: int
    user_name: str
    action: str
    volume_code: str
    issue_code: str
    page_id: int
    page_number: int
    timestamp: datetime