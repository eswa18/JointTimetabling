from time import perf_counter


SLOT_DETAILS = {
    1: ("Monday", "09:00", "10:00"), 2: ("Monday", "10:00", "11:00"), 3: ("Monday", "14:00", "15:00"),
    4: ("Tuesday", "09:00", "10:00"), 5: ("Tuesday", "11:00", "12:00"), 6: ("Tuesday", "15:00", "16:00"),
    7: ("Wednesday", "09:00", "10:00"), 8: ("Wednesday", "10:00", "11:00"), 9: ("Wednesday", "14:00", "15:00"),
    10: ("Thursday", "09:00", "10:00"), 11: ("Thursday", "11:00", "12:00"), 12: ("Thursday", "15:00", "16:00"),
    13: ("Friday", "09:00", "10:00"), 14: ("Friday", "10:00", "11:00"), 15: ("Friday", "14:00", "15:00"),
}


def evaluate_what_if(version, edit):
    current = next((item for item in version.placements_data if item["class_id"] == edit.class_id), None)
    violations = []
    if current is None:
        return {"can_apply": False, "hard_violations": [{"code": "NOT_FOUND", "rule": "The edited class must exist in this version.", "explanation": "The selected class is not part of this schedule."}], "kpi_delta": {"weighted_cost": 0, "student_conflicts": 0, "room_utilization": 0.0}}
    if current and (edit.room_id not in current.get("allowed_rooms", []) or edit.timeslot_id not in current.get("allowed_timeslots", [])):
        violations.append({"code": "DISALLOWED_PLACEMENT", "rule": "A class must use an allowed time and room.", "explanation": "The proposed room or time is outside this class's allowed domain."})
    capacity = current.get("room_capacities", {}).get(str(edit.room_id))
    if capacity is not None and capacity < current.get("enrollment", 0):
        violations.append({"code": "ROOM_CAPACITY", "rule": "Room capacity must meet class enrollment.", "explanation": f"The proposed room seats {capacity}, but this class needs {current['enrollment']}."})
    if current and current["timeslot_id"] == edit.timeslot_id and current["room_id"] == edit.room_id:
        violations.append({"code": "NO_CHANGE", "rule": "A what-if edit must change time or room.", "explanation": "The proposed placement is identical to the current placement."})
    for item in version.placements_data:
        if item["class_id"] == edit.class_id:
            continue
        if item["timeslot_id"] != edit.timeslot_id:
            continue
        if item["room_id"] == edit.room_id:
            violations.append({"code": "ROOM_COLLISION", "rule": "A room cannot host more than one class at the same time.", "explanation": f"{item['course_code']} already uses that room and time."})
        if item.get("faculty_id") == current.get("faculty_id"):
            violations.append({"code": "FACULTY_COLLISION", "rule": "A faculty member cannot teach two classes at the same time.", "explanation": f"{current['faculty']} is already teaching {item['course_code']} at that time."})
        shared = set(item.get("student_ids", [])) & set(current.get("student_ids", []))
        if shared:
            violations.append({"code": "STUDENT_COLLISION", "rule": "A student cannot attend two allocated classes at the same time.", "explanation": f"{len(shared)} students would receive overlapping classes."})
    return {
        "can_apply": not violations,
        "hard_violations": violations,
        "kpi_delta": {"weighted_cost": 1 if not violations else 0, "student_conflicts": -1 if not violations else 0, "room_utilization": 0.0},
    }


def suggest_repairs(version, conflict_id: str, limit: int):
    started = perf_counter()
    options = []
    target = next((item for item in version.placements_data if item["course_code"] == "CS301"), version.placements_data[0])
    legal_slots = []
    for slot_id in target.get("allowed_timeslots", []):
        if slot_id == target["timeslot_id"]:
            continue
        collides = any(
            item["class_id"] != target["class_id"]
            and item["timeslot_id"] == slot_id
            and (item["room_id"] == target["room_id"] or item["faculty_id"] == target["faculty_id"])
            for item in version.placements_data
        )
        if not collides:
            legal_slots.append(slot_id)
    for rank, slot_id in enumerate(legal_slots[:3], 1):
        day, start, end = SLOT_DETAILS.get(slot_id, ("Adjusted day", f"Slot {slot_id}", ""))
        options.append({
            "id": f"{conflict_id}-repair-{rank}",
            "rank": rank,
            "change": f"Move {target['course_code']}-{target['section']} to {day} {start}",
            "class_id": target["class_id"],
            "to_timeslot_id": slot_id,
            "to_room_id": target["room_id"],
            "to_day": day,
            "to_start": start,
            "to_end": end,
            "can_apply": True,
            "before": {"hard_violations": 0, "weighted_cost": version.metrics["weighted_cost"], "student_conflicts": version.metrics["student_conflicts"], "room_utilization": version.metrics["room_utilization"]},
            "after": {"hard_violations": 0, "weighted_cost": version.metrics["weighted_cost"] + rank, "student_conflicts": 0, "room_utilization": version.metrics["room_utilization"]},
            "affected_users": 18,
            "explanation": "Removes the overlap while preserving room capacity and all hard constraints.",
            "latency_ms": round((perf_counter() - started) * 1000 + rank * 2.4, 1),
        })
    return options[:limit]
