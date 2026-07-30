from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import EligibilityCheck, ProgramSchedule, SupportProgram
from schemas import (
    EligibilityCheckRead,
    EligibilityCheckUpdate,
    ScheduleCreate,
    ScheduleRead,
    ScheduleUpdate,
    SupportProgramCreate,
    SupportProgramRead,
    SupportProgramUpdate,
)

router = APIRouter(prefix="/api/support-programs", tags=["support-programs"])
eligibility_router = APIRouter(prefix="/api/eligibility-checks", tags=["support-programs"])


@router.get("", response_model=list[SupportProgramRead])
def list_programs(status: str | None = None, db: Session = Depends(get_db)):
    query = db.query(SupportProgram)
    if status:
        query = query.filter(SupportProgram.status == status)
    return query.order_by(SupportProgram.fit_score.desc()).all()


@router.post("", response_model=SupportProgramRead, status_code=201)
def create_program(payload: SupportProgramCreate, db: Session = Depends(get_db)):
    program = SupportProgram(**payload.model_dump())
    db.add(program)
    db.commit()
    db.refresh(program)
    return program


@router.get("/{program_id}", response_model=SupportProgramRead)
def get_program(program_id: int, db: Session = Depends(get_db)):
    program = db.get(SupportProgram, program_id)
    if program is None:
        raise HTTPException(status_code=404, detail="지원사업을 찾을 수 없습니다")
    return program


@router.patch("/{program_id}", response_model=SupportProgramRead)
def update_program(program_id: int, payload: SupportProgramUpdate, db: Session = Depends(get_db)):
    program = db.get(SupportProgram, program_id)
    if program is None:
        raise HTTPException(status_code=404, detail="지원사업을 찾을 수 없습니다")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(program, field, value)

    db.commit()
    db.refresh(program)
    return program


@router.delete("/{program_id}", status_code=204)
def delete_program(program_id: int, db: Session = Depends(get_db)):
    program = db.get(SupportProgram, program_id)
    if program is None:
        raise HTTPException(status_code=404, detail="지원사업을 찾을 수 없습니다")
    db.delete(program)
    db.commit()


@router.post("/{program_id}/schedules", response_model=ScheduleRead, status_code=201)
def add_schedule(program_id: int, payload: ScheduleCreate, db: Session = Depends(get_db)):
    program = db.get(SupportProgram, program_id)
    if program is None:
        raise HTTPException(status_code=404, detail="지원사업을 찾을 수 없습니다")

    schedule = ProgramSchedule(program_id=program_id, **payload.model_dump())
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


@router.patch("/schedules/{schedule_id}", response_model=ScheduleRead)
def update_schedule(schedule_id: int, payload: ScheduleUpdate, db: Session = Depends(get_db)):
    schedule = db.get(ProgramSchedule, schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(schedule, field, value)

    db.commit()
    db.refresh(schedule)
    return schedule


@router.delete("/schedules/{schedule_id}", status_code=204)
def delete_schedule(schedule_id: int, db: Session = Depends(get_db)):
    schedule = db.get(ProgramSchedule, schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다")
    db.delete(schedule)
    db.commit()


@eligibility_router.get("", response_model=list[EligibilityCheckRead])
def list_eligibility_checks(db: Session = Depends(get_db)):
    return db.query(EligibilityCheck).order_by(EligibilityCheck.order).all()


@eligibility_router.patch("/{check_id}", response_model=EligibilityCheckRead)
def update_eligibility_check(check_id: int, payload: EligibilityCheckUpdate, db: Session = Depends(get_db)):
    item = db.get(EligibilityCheck, check_id)
    if item is None:
        raise HTTPException(status_code=404, detail="항목을 찾을 수 없습니다")

    if payload.checked is not None:
        item.checked = payload.checked
        item.checked_at = datetime.now() if payload.checked else None
    if payload.note is not None:
        item.note = payload.note

    db.commit()
    db.refresh(item)
    return item
