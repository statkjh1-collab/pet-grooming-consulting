"""이미 시드된 DB에 '모두의 창업 집중' 방향(2026-12)과 원펫랩 사업계획 내용을 반영하는 1회성 스크립트.

seed.py는 데이터가 이미 있으면 건너뛰므로, 운영 DB(Supabase)에는 이 스크립트로 반영한다.
여러 번 실행해도 결과가 같다(멱등). 사용자가 화면에서 체크한 자격 항목·추가한 일정은 건드리지 않는다.

실행: python apply_focus_modoo.py  (backend/ 디렉토리 안에서, .env의 DATABASE_URL 사용)
"""

import copy

from database import SessionLocal
from models import EligibilityCheck, ProgramSchedule, SupportProgram
from seed import ELIGIBILITY_CHECKS, SUPPORT_PROGRAMS

FOCUS_NOTE = "[2026-12 방향 결정] 예산 80% 삭감·선발 축소 추세라 우선순위에서 내리고 모두의 창업에 집중. 참고용으로만 보관. "


def _seed_program(name):
    return copy.deepcopy(next(p for p in SUPPORT_PROGRAMS if p["name"] == name))


def apply():
    db = SessionLocal()
    try:
        # 1) 예비창업패키지: 우선순위 내림
        yechang = db.query(SupportProgram).filter(SupportProgram.name == "예비창업패키지").first()
        if yechang:
            yechang.status = "제외"
            yechang.fit_score = min(yechang.fit_score, 2)
            if not (yechang.memo or "").startswith("[2026-12 방향 결정]"):
                yechang.memo = FOCUS_NOTE + (yechang.memo or "")
            for s in db.query(ProgramSchedule).filter(ProgramSchedule.program_id == yechang.id):
                s.alert = False
            print("예비창업패키지: 상태 '제외', 적합도 2, 알림 해제")

        # 2) 모두의 창업: seed.py 내용으로 필드 갱신, 일정은 단계명 기준으로 추가/갱신
        data = _seed_program("모두의 창업 프로젝트")
        schedules = data.pop("schedules")
        modoo = db.query(SupportProgram).filter(SupportProgram.name == data["name"]).first()
        if modoo is None:
            modoo = SupportProgram(**data)
            db.add(modoo)
            db.flush()
        else:
            for field, value in data.items():
                setattr(modoo, field, value)

        renamed = {"2026 접수(참고)": "2026 1차 접수(참고)", "2027 공고(예상)": "2027 1차 접수(예상)"}
        existing = {s.phase: s for s in db.query(ProgramSchedule).filter(ProgramSchedule.program_id == modoo.id)}
        for old, new in renamed.items():
            if old in existing and new not in existing:
                existing[old].phase = new
                existing[new] = existing.pop(old)
        for sched in schedules:
            row = existing.get(sched["phase"])
            if row is None:
                db.add(ProgramSchedule(program_id=modoo.id, **sched))
            else:
                for field, value in sched.items():
                    setattr(row, field, value)
        print("모두의 창업 프로젝트: 사업계획 기준으로 정보·일정 갱신")

        # 3) 공통 자격 체크: 없는 항목만 추가 (기존 체크 상태 유지)
        labels = {c.label for c in db.query(EligibilityCheck)}
        next_order = db.query(EligibilityCheck).count()
        for label in ELIGIBILITY_CHECKS:
            if label not in labels:
                db.add(EligibilityCheck(label=label, order=next_order))
                next_order += 1
                print(f"자격 체크 추가: {label}")

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    apply()
