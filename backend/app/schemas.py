from datetime import date
from pydantic import BaseModel

class TimesheetRequest(BaseModel): 
    period_start: date
    period_end: date
    work_hours: str
    user: str
    nric: str
    pos: str