from app.services.notion_script import format_absence_data
import holidays
from datetime import date, timedelta

from openpyxl import load_workbook  # for editting workbooks

from enum import IntEnum

from pathlib import Path

TEMPLATE_PATH = Path(__file__).resolve().parents[2] / "templates" / "Monthly Timesheet.xlsx"    # get the file that this script will edit

def get_details_from_user(): 
    name = input("Full name: ") 
    target_month = input("Month (In this exact format \"Feb-Mar\")): ")
    work_hours = input("What are your work hours: ")
    nric = input("Last 3 digits of your NRIC: ")
    role = input("What is your title/role: ")
    return name, target_month, work_hours, nric, role

def get_holidays(period=""): 
    sg_holidays = holidays.Singapore(years=2026, observed=True)
    return sg_holidays

def load_wb(month): 
    wb = load_workbook(TEMPLATE_PATH)
    ws_name = wb.sheetnames[0]
    ws = wb[ws_name]
    ws.title = month
    return wb, ws

def fill_particulars(self): 
    for row in self.ws.iter_rows(min_row=5, max_row=9): 
        match (row[0].value or "").strip():
            case "Name in NRIC:": 
                row[1].value = self.user
            case "NRIC (last four characters e.g. 123N):": 
                row[1].value = self.nric_last_four
            case "Internship Position held:": 
                row[1].value = self.position
                
class Col(IntEnum):
    DATE = 0
    DAY = 1
    ATTENDANCE = 2
    WORKING_HOURS = 3
    OVERTIME_HOURS = 4
    REMARKS = 5
                
def fill_dates_and_attendance(self): 
    i = len(self.dates)
    start_pos = 18
    end_pos = 18 + i -1
    absent_dates = format_absence_data()
    for indx, row in enumerate(self.ws.iter_rows(min_row=start_pos, max_row=end_pos)): 
        date = self.dates[indx]
        row[Col.DATE].value = date
        row[Col.DAY].value = date.strftime("%A")
        if date.isoweekday() > 5: 
            row[Col.ATTENDANCE].value = "Non-Work Day"
        elif date in self.holiday_dates: 
            row[Col.ATTENDANCE].value = "Holiday"
            row[Col.REMARKS].value = self.holiday_obj[date]
        elif date in absent_dates: 
            row[Col.ATTENDANCE].value = "Absent"
        elif date.isoweekday() <= 5:  # Mon starts at 1, Sun = 7
            row[Col.ATTENDANCE].value = "Full Day Work"
            row[Col.WORKING_HOURS].value = self.work_hours
        row[0].offset(row=1).value = ""       #Hardcoded to reset the next cell down to "", so that for months with only 30 days there won't be an empty/ cell with bad data
    
class EditExcel: 
    def __init__(self, period_start: date, period_end: date, work_hours: str, user: str, nric: str, pos: str):
        self.period_start = period_start
        self.period_end = period_end
        # set the month to 1 word if it's the same start and end months (aug), if not it is set to start_month - end_month (aug-sep)
        if period_start.month == period_end.month: 
            self.month = period_start.strftime("%B")[0:3]   # get the month in string and cut the string to only have the first 3 letters
        else: 
            self.month=f"{period_start.strftime("%B")[0:3]}-{period_end.strftime("%B")[0:3]}"
        # work hours will be the string field to fill into the attendence sheet. Input in the format the user wants the string to be in
        self.work_hours=work_hours
        self.user=user
        self.nric_last_four=nric
        self.position=pos   # role/ position in the company 
    def edit_excel(self):
        new_file = Path(__file__).resolve().parents[2] / "results" / f'{self.month} Timesheet.xlsx'
        self.wb, self.ws = load_wb(self.month)
        self.fill_particulars()
        self.dates = []
        current = self.period_start
        while current <= self.period_end: 
            self.dates.append(current)
            current += timedelta(days=1)
        self.holiday_obj = get_holidays()   # outputs a dict with key -> date and value -> holiday name (str)
        self.holiday_dates = list(self.holiday_obj.keys())
        
        self.fill_dates()
        new_file.unlink(missing_ok=True)
        self.wb.save(new_file)
        
    fill_particulars = fill_particulars
    fill_dates = fill_dates_and_attendance
        
def main(): 
    print(TEMPLATE_PATH)
    
if __name__ == "__main__": 
    main()