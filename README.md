# Stats Dashboard APIs

## Overview

Implemented the remaining backend APIs required for the Stats page using the existing database models, workflow states, and authentication system.

## API Endpoints

| Endpoint (GET) | Description | Status |
|---|---|---|
| `/api/dashboard/progress` | Overall progress | Existing, tested |
| `/api/volumes` | Volume-wise and issue-wise progress | Existing, tested |
| `/api/dashboard/completions/weekly` | Weekly completions | Implemented and tested |
| `/api/dashboard/qc-users` | QC user statistics | Implemented and tested |
| `/api/dashboard/recent-activity` | Recent workflow activity | Implemented and tested |

## Implementation Details

### 1. Weekly Completions

- Returns completion statistics for 26 weeks, including the current week.
- Uses approved review events to calculate historical completions.
- Counts distinct approved pages within each week.
- Uses Monday as the start of each week (UTC).
- Returns zero for weeks without approvals.

### 2. QC User Statistics

Returns the following statistics for each active QC user:

- **Completed:** Completed pages attributed to the author of the currently approved revision.
- **In Review:** Pages awaiting review, attributed to the author of the latest submitted revision.
- **Sent Back:** Pages requiring changes whose latest review decision is `sent_back`, attributed to the revision author.
- **In Progress:** Pages currently in progress with active, non-expired assignments belonging to the user.
- **Last Active:** Latest revision, assignment, or review activity timestamp.

The implementation uses grouped database queries instead of executing individual queries for each user, avoiding the N+1 query pattern.

Revision attribution is based on approved revisions and review history rather than simply using the latest saved draft.

### 3. Recent Activity

- Returns the latest 10 submission and approval events.
- Includes user details, action, volume code, issue code, page number, and timestamp.
- Results are ordered from newest to oldest.
- Approval represents QC approval, not actual PDF publication.

## Access Control

All dashboard endpoints require authentication.

The QC user statistics and recent activity endpoints are restricted to Admin and Publisher roles using the existing authorization mechanism.

## Files Modified

- `api.py` — Added API endpoints and access restrictions.
- `schemas.py` — Added structured response models.
- `service.py` — Implemented database aggregation queries and statistics logic.

No new database tables or external dependencies were introduced.

## Testing

All five endpoints were successfully tested locally using PostgreSQL, Swagger UI, and PowerShell.

The synthetic test dataset included:

- 2 volumes
- 3 issues
- 10 pages
- 3 completed pages
- 2 pages awaiting review
- 1 page requiring changes
- 1 page in progress
- 3 unverified pages

| Test | Result |
|---|---|
| Overall progress | Passed (200) |
| Volume-wise progress | Passed (200) |
| Weekly completions | Passed (200) |
| QC user statistics | Passed (200) |
| Recent activity | Passed (200) |
| Unauthenticated access | Passed (401) |
| Restricted QC user access | Passed (403) |
| Admin access | Passed (200) |
| Python syntax validation | Passed |

## Review Notes

- Multi-user revision attribution and Publisher access require additional validation.
- Reporting window, statistics definitions, role restrictions, and recent activity limit are open for maintainer review.
- Production data validation and frontend integration have not been performed.
- During local database setup, migration `0002_jbnhs_schema.py` failed due to a missing `pages_status_qc_state_check` constraint. The temporary local migration fix is intentionally excluded from this contribution.

## Feature Branch

`feature/stats-dashboard-api`
