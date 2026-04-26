from sqlalchemy import func, desc, select
from sqlalchemy.orm import Session

from src.db import get_session_factory
from src.models import Grade, Group, Student, Subject, Teacher


def select_1(session: Session):
    """Find 5 students with highest avg grade across all subjects."""
    stmt = (
        select(Student.id, Student.fullname, func.avg(Grade.grade).label("avg_grade"))
        .join(Grade, Grade.student_id == Student.id)
        .group_by(Student.id)
        .order_by(desc("avg_grade"))
        .limit(5)
    )
    return session.execute(stmt).all()


def select_2(session: Session, subject_id: int):
    """Find student with highest avg grade for a specific subject."""
    stmt = (
        select(Student.id, Student.fullname, func.avg(Grade.grade).label("avg_grade"))
        .join(Grade, Grade.student_id == Student.id)
        .where(Grade.subject_id == subject_id)
        .group_by(Student.id)
        .order_by(desc("avg_grade"))
        .limit(1)
    )
    return session.execute(stmt).first()


def select_3(session: Session, subject_id: int):
    """Find average grade in groups for a specific subject."""
    stmt = (
        select(Group.id, Group.name, func.avg(Grade.grade).label("avg_grade"))
        .join(Student, Student.group_id == Group.id)
        .join(Grade, Grade.student_id == Student.id)
        .where(Grade.subject_id == subject_id)
        .group_by(Group.id)
        .order_by(Group.name)
    )
    return session.execute(stmt).all()


def select_4(session: Session):
    """Find average grade across all grades table."""
    stmt = select(func.avg(Grade.grade).label("avg_grade"))
    return session.execute(stmt).scalar_one()


def select_5(session: Session, teacher_id: int):
    """Find courses taught by a specific teacher."""
    stmt = select(Subject.id, Subject.name).where(Subject.teacher_id == teacher_id).order_by(
        Subject.name
    )
    return session.execute(stmt).all()


def select_6(session: Session, group_id: int):
    """Find list of students in a specific group."""
    stmt = (
        select(Student.id, Student.fullname)
        .where(Student.group_id == group_id)
        .order_by(Student.fullname)
    )
    return session.execute(stmt).all()


def select_7(session: Session, group_id: int, subject_id: int):
    """Find grades of students in a group for a specific subject."""
    stmt = (
        select(Student.id, Student.fullname, Grade.grade, Grade.created_at)
        .join(Grade, Grade.student_id == Student.id)
        .where(Student.group_id == group_id, Grade.subject_id == subject_id)
        .order_by(Student.fullname, Grade.created_at.desc())
    )
    return session.execute(stmt).all()


def select_8(session: Session, teacher_id: int):
    """Find average grade a teacher gives across their subjects."""
    stmt = (
        select(func.avg(Grade.grade).label("avg_grade"))
        .join(Subject, Subject.id == Grade.subject_id)
        .where(Subject.teacher_id == teacher_id)
    )
    return session.execute(stmt).scalar_one()


def select_9(session: Session, student_id: int):
    """Find list of courses visited by a specific student (distinct subjects)."""
    stmt = (
        select(Subject.id, Subject.name)
        .join(Grade, Grade.subject_id == Subject.id)
        .where(Grade.student_id == student_id)
        .distinct()
        .order_by(Subject.name)
    )
    return session.execute(stmt).all()


def select_10(session: Session, student_id: int, teacher_id: int):
    """List courses taught to a student by a specific teacher."""
    stmt = (
        select(Subject.id, Subject.name)
        .join(Grade, Grade.subject_id == Subject.id)
        .where(Grade.student_id == student_id, Subject.teacher_id == teacher_id)
        .distinct()
        .order_by(Subject.name)
    )
    return session.execute(stmt).all()


def _pick_ids(session: Session):
    subject_id = session.execute(select(Subject.id).order_by(Subject.id).limit(1)).scalar_one()
    teacher_id = session.execute(select(Teacher.id).order_by(Teacher.id).limit(1)).scalar_one()
    group_id = session.execute(select(Group.id).order_by(Group.id).limit(1)).scalar_one()
    student_id = session.execute(select(Student.id).order_by(Student.id).limit(1)).scalar_one()
    return subject_id, teacher_id, group_id, student_id


if __name__ == "__main__":
    session_factory = get_session_factory()
    with session_factory() as session:
        subject_id, teacher_id, group_id, student_id = _pick_ids(session)

        # Windows console can be cp1252 -> avoid printing non-ascii names directly.
        print("select_1 rows:", len(select_1(session)))
        row = select_2(session, subject_id)
        print("select_2 found:", row is not None)
        print("select_3 rows:", len(select_3(session, subject_id)))
        print("select_4 avg:", select_4(session))
        print("select_5 rows:", len(select_5(session, teacher_id)))
        print("select_6 rows:", len(select_6(session, group_id)))
        print("select_7 sample rows:", len(select_7(session, group_id, subject_id)[:5]))
        print("select_8 avg:", select_8(session, teacher_id))
        print("select_9 rows:", len(select_9(session, student_id)))
        print("select_10 rows:", len(select_10(session, student_id, teacher_id)))

