import random
from datetime import datetime, timedelta

from faker import Faker
from sqlalchemy.orm import Session

from src.db import get_session_factory
from src.models import Grade, Group, Student, Subject, Teacher


def seed(
    *,
    n_groups: int = 3,
    n_teachers: int = 4,
    n_subjects: int = 7,
    n_students: int = 40,
    max_grades_per_student: int = 20,
) -> None:
    """
    Fill DB with random demo data.

    Target volumes (per task):
    - ~30-50 students
    - 3 groups
    - 3-5 teachers
    - 5-8 subjects
    - up to 20 grades per student across all subjects
    """

    fake = Faker("uk_UA")
    session_factory = get_session_factory()

    with session_factory() as session:
        _truncate_all(session)

        groups = _create_groups(session, n_groups)
        teachers = _create_teachers(session, n_teachers)
        subjects = _create_subjects(session, n_subjects, teachers)
        students = _create_students(session, n_students, groups)
        _create_grades(session, students, subjects, max_grades_per_student)

        session.commit()

        print(
            f"Seeded: groups={len(groups)}, teachers={len(teachers)}, "
            f"subjects={len(subjects)}, students={len(students)}, grades={session.query(Grade).count()}"
        )


def _truncate_all(session: Session) -> None:
    # Keep it simple for homework: clear tables in FK-safe order.
    session.query(Grade).delete()
    session.query(Subject).delete()
    session.query(Student).delete()
    session.query(Teacher).delete()
    session.query(Group).delete()
    session.commit()


def _create_groups(session: Session, n: int) -> list[Group]:
    groups: list[Group] = []
    for i in range(n):
        groups.append(Group(name=f"AD-{101 + i}"))
    session.add_all(groups)
    session.flush()
    return groups


def _create_teachers(session: Session, n: int) -> list[Teacher]:
    fake = Faker("uk_UA")
    teachers = [Teacher(fullname=fake.name()) for _ in range(n)]
    session.add_all(teachers)
    session.flush()
    return teachers


def _create_subjects(session: Session, n: int, teachers: list[Teacher]) -> list[Subject]:
    # A few realistic subject names; fallback to Faker words if needed.
    base_names = [
        "Python",
        "Databases",
        "Web",
        "Algorithms",
        "Docker",
        "Testing",
        "Networking",
        "Linux",
    ]
    random.shuffle(base_names)
    names = base_names[:n]
    subjects = [Subject(name=name, teacher=random.choice(teachers)) for name in names]
    session.add_all(subjects)
    session.flush()
    return subjects


def _create_students(session: Session, n: int, groups: list[Group]) -> list[Student]:
    fake = Faker("uk_UA")
    students = [Student(fullname=fake.name(), group=random.choice(groups)) for _ in range(n)]
    session.add_all(students)
    session.flush()
    return students


def _create_grades(
    session: Session,
    students: list[Student],
    subjects: list[Subject],
    max_grades_per_student: int,
) -> None:
    now = datetime.now()
    for st in students:
        n_grades = random.randint(max(8, max_grades_per_student // 2), max_grades_per_student)
        for _ in range(n_grades):
            subj = random.choice(subjects)
            value = random.randint(1, 12)
            when = now - timedelta(days=random.randint(0, 120))
            session.add(
                Grade(
                    student=st,
                    subject=subj,
                    grade=value,
                    created_at=when,
                )
            )


if __name__ == "__main__":
    seed()

