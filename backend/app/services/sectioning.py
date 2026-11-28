def allocate_students(dataset_payload: dict, placements: list[dict]):
    allocations = []
    classes = {item["course_code"]: item for item in placements}
    for student in dataset_payload["students"]:
        requested = dataset_payload["requests"].get(student["identifier"], [])
        for code in requested:
            if code in classes:
                allocations.append({"student_id": student["identifier"], "course_code": code, "section": classes[code]["section"]})
    return allocations

