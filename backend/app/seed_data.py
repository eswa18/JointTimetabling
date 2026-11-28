import hashlib
import json

from sqlalchemy import update

from .models import Dataset
from .services.constraints import Problem, Room, ScheduledClass, Timeslot


COURSES = [
    {"code": "CS301", "name": "Design and Analysis of Algorithms", "department": "CSE"},
    {"code": "CS302", "name": "Artificial Intelligence", "department": "CSE"},
    {"code": "CS303", "name": "Database Systems", "department": "CSE"},
    {"code": "MA204", "name": "Discrete Mathematics", "department": "Mathematics"},
    {"code": "EC210", "name": "Digital Logic", "department": "Electronics"},
    {"code": "HS201", "name": "Professional Communication", "department": "Humanities"},
]

ROOMS = [
    {"id": 1, "name": "C-201", "capacity": 60, "features": ["projector"]},
    {"id": 2, "name": "C-202", "capacity": 45, "features": ["projector"]},
    {"id": 3, "name": "Lab-1", "capacity": 36, "features": ["computers"]},
    {"id": 4, "name": "Seminar-4", "capacity": 30, "features": ["smart-board"]},
]

TIMESLOTS = [
    {"id": index + 1, "day": day, "start": start, "end": end}
    for index, (day, start, end) in enumerate(
        [
            ("Monday", "09:00", "10:00"), ("Monday", "10:00", "11:00"), ("Monday", "14:00", "15:00"),
            ("Tuesday", "09:00", "10:00"), ("Tuesday", "11:00", "12:00"), ("Tuesday", "15:00", "16:00"),
            ("Wednesday", "09:00", "10:00"), ("Wednesday", "10:00", "11:00"), ("Wednesday", "14:00", "15:00"),
            ("Thursday", "09:00", "10:00"), ("Thursday", "11:00", "12:00"), ("Thursday", "15:00", "16:00"),
            ("Friday", "09:00", "10:00"), ("Friday", "10:00", "11:00"), ("Friday", "14:00", "15:00"),
        ]
    )
]


def sample_payload():
    students = [{"identifier": f"2300030{index:03d}", "name": f"Student {index:02d}", "cohort": "CSE-4" if index <= 18 else "CSE-3"} for index in range(1, 25)]
    faculty = [{"id": index, "name": name} for index, name in enumerate(["Dr. Anitha Rao", "Dr. Kiran Kumar", "Dr. Meera Devi", "Dr. Ravi Teja", "Dr. S. Lakshmi"], 1)]
    classes = []
    for index in range(12):
        course = COURSES[index // 2]
        classes.append({
            "id": index + 1,
            "course_code": course["code"],
            "course_name": course["name"],
            "section": "A" if index % 2 == 0 else "B",
            "enrollment": 24 if index % 2 == 0 else 18,
            "faculty_id": index % 5 + 1,
            "allowed_rooms": [4] if index == 0 else [1, 2, 3, 4],
            "allowed_timeslots": list(range(1, 16)),
            "student_ids": list(range(1 + (index % 2) * 12, 13 + (index % 2) * 12)),
        })
    requests = {}
    course_codes = [item["code"] for item in COURSES]
    for index, student in enumerate(students):
        requests[student["identifier"]] = [course_codes[(index + offset) % 6] for offset in range(4)]
    return {
        "name": "KL University Demonstration Dataset",
        "courses": COURSES,
        "rooms": ROOMS,
        "timeslots": TIMESLOTS,
        "faculty": faculty,
        "students": students,
        "classes": classes,
        "requests": requests,
    }


def load_sample_dataset(session):
    payload = sample_payload()
    session.execute(update(Dataset).values(active=False))
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    dataset = Dataset(name=payload["name"], source="sample", checksum=digest, active=True, payload=payload)
    session.add(dataset)
    session.flush()
    return dataset


def build_problem(payload: dict):
    rooms = {item["id"]: Room(item["id"], item["name"], item["capacity"]) for item in payload["rooms"]}
    timeslots = {item["id"]: Timeslot(item["id"], item["day"], item["start"], item["end"]) for item in payload["timeslots"]}
    classes = {
        item["id"]: ScheduledClass(
            item["id"], item["course_code"], item["section"], item["enrollment"], item["faculty_id"],
            tuple(item["allowed_rooms"]), tuple(item["allowed_timeslots"]), tuple(item["student_ids"]),
        )
        for item in payload["classes"]
    }
    return Problem(rooms, timeslots, classes)


def summarize_dataset(dataset: Dataset):
    payload = dataset.payload
    return {
        "id": dataset.id,
        "name": dataset.name,
        "source": dataset.source,
        "checksum": dataset.checksum,
        "status": dataset.status,
        "counts": {
            "courses": len(payload["courses"]),
            "classes": len(payload["classes"]),
            "rooms": len(payload["rooms"]),
            "faculty": len(payload["faculty"]),
            "students": len(payload["students"]),
            "requests": sum(len(items) for items in payload["requests"].values()),
        },
    }
