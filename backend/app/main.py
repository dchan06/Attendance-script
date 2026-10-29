from fastapi import FastAPI
from app.schemas import * 
from app.services.edit_excel import *

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/generate")
def generate(req: TimesheetRequest): 
    editor = EditExcel(
        period_start=req.period_start, 
        period_end=req.period_end, 
        work_hours=req.work_hours, 
        user=req.user,
        nric=req.nric,
        pos=req.pos
    )
    return editor.edit_excel()
    