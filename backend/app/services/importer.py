import hashlib
import xml.etree.ElementTree as ElementTree
from dataclasses import dataclass

from sqlalchemy import update

from ..errors import ImportFailure
from ..models import Dataset


@dataclass(frozen=True)
class ParsedRoom:
    identifier: str
    capacity: int


@dataclass(frozen=True)
class ParsedClass:
    identifier: str
    course_code: str
    enrollment: int
    faculty: str
    room_ids: tuple[str, ...]
    times: tuple[str, ...]


@dataclass(frozen=True)
class ParsedDataset:
    name: str
    rooms: tuple[ParsedRoom, ...]
    courses: tuple[dict, ...]
    classes: tuple[ParsedClass, ...]
    checksum: str


def parse_itc_xml(payload: bytes):
    if len(payload) > 5_000_000:
        raise ImportFailure("FILE_TOO_LARGE", "XML files must be 5 MB or smaller")
    try:
        root = ElementTree.fromstring(payload)
    except ElementTree.ParseError as exc:
        raise ImportFailure("INVALID_XML", f"Malformed XML: {exc}") from exc
    if root.tag != "problem":
        raise ImportFailure("UNSUPPORTED_ROOT", "Expected a <problem> root element")
    room_nodes = root.findall("./rooms/room")
    course_nodes = root.findall("./courses/course")
    class_nodes = root.findall("./classes/class")
    room_ids = [node.get("id") for node in room_nodes]
    course_ids = [node.get("id") for node in course_nodes]
    if len(room_ids) != len(set(room_ids)) or len(course_ids) != len(set(course_ids)):
        raise ImportFailure("DUPLICATE_IDENTIFIER", "Room and course identifiers must be unique")
    rooms = []
    for node in room_nodes:
        capacity = int(node.get("capacity", "0"))
        if capacity <= 0:
            raise ImportFailure("INVALID_CAPACITY", f"Room {node.get('id')} must have positive capacity")
        rooms.append(ParsedRoom(node.get("id"), capacity))
    courses = tuple({"code": node.get("id"), "name": node.get("name", node.get("id"))} for node in course_nodes)
    classes = []
    max_capacity = max((room.capacity for room in rooms), default=0)
    for node in class_nodes:
        code = node.get("course")
        listed_rooms = tuple(filter(None, node.get("rooms", "").split()))
        times = tuple(filter(None, node.get("times", "").split()))
        enrollment = int(node.get("enrollment", "0"))
        if code not in course_ids:
            raise ImportFailure("MISSING_COURSE", f"Class {node.get('id')} references unknown course {code}")
        if not listed_rooms or any(room not in room_ids for room in listed_rooms):
            raise ImportFailure("MISSING_ROOM", f"Class {node.get('id')} has an unknown or empty room domain")
        if not times:
            raise ImportFailure("EMPTY_TIME_DOMAIN", f"Class {node.get('id')} has no allowed times")
        if enrollment > max_capacity:
            raise ImportFailure("NO_CAPACITY", f"No allowed room can hold class {node.get('id')}")
        classes.append(ParsedClass(node.get("id"), code, enrollment, node.get("faculty", "Unassigned"), listed_rooms, times))
    return ParsedDataset(root.get("name", "Imported ITC Dataset"), tuple(rooms), courses, tuple(classes), hashlib.sha256(payload).hexdigest())


def persist_parsed_dataset(session, parsed: ParsedDataset):
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    room_index = {room.identifier: index + 1 for index, room in enumerate(parsed.rooms)}
    time_names = sorted({time for item in parsed.classes for time in item.times})
    time_index = {name: index + 1 for index, name in enumerate(time_names)}
    payload = {
        "name": parsed.name,
        "courses": list(parsed.courses),
        "rooms": [{"id": index + 1, "name": room.identifier, "capacity": room.capacity} for index, room in enumerate(parsed.rooms)],
        "timeslots": [{"id": index + 1, "day": days[index % 5], "start": "09:00", "end": "10:00", "label": name} for index, name in enumerate(time_names or ["DEFAULT-09"])],
        "faculty": [{"id": 1, "name": "Imported Faculty"}],
        "students": [],
        "requests": {},
        "classes": [
            {
                "id": index + 1, "course_code": item.course_code, "course_name": item.course_code, "section": "A",
                "enrollment": item.enrollment, "faculty_id": 1, "allowed_rooms": [room_index[name] for name in item.room_ids],
                "allowed_timeslots": [time_index[name] for name in item.times], "student_ids": [],
            }
            for index, item in enumerate(parsed.classes)
        ],
    }
    session.execute(update(Dataset).values(active=False))
    dataset = Dataset(name=parsed.name, source="itc-xml", checksum=parsed.checksum, active=True, payload=payload)
    session.add(dataset)
    session.flush()
    return dataset
