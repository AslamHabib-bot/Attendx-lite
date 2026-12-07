"""Attendance maths. Plain integer arithmetic, no AI, so the numbers are always exact."""


def attendance_status(attended: int, total: int, minimum_percent: int = 75) -> dict:
    """Return percent, how many future classes can be missed, and how many
    classes in a row must be attended to reach the minimum."""
    if total <= 0:
        return {"percent": 0.0, "can_miss": 0, "must_attend": 0}

    percent = round(attended / total * 100, 1)

    if attended * 100 >= minimum_percent * total:
        # largest x with attended / (total + x) >= minimum
        can_miss = (attended * 100) // minimum_percent - total
        return {"percent": percent, "can_miss": can_miss, "must_attend": 0}

    # smallest y with (attended + y) / (total + y) >= minimum
    need = minimum_percent * total - 100 * attended
    must_attend = -(-need // (100 - minimum_percent))  # ceiling division
    return {"percent": percent, "can_miss": 0, "must_attend": must_attend}


def build_facts(subjects: dict, minimum_percent: int = 75) -> str:
    """Turn the subject table into the FACTS text the AI is allowed to use."""
    lines = []
    for name, d in subjects.items():
        s = attendance_status(d["attended"], d["total"], minimum_percent)
        lines.append(
            f"{name}: attended {d['attended']}/{d['total']}, {s['percent']}%, "
            f"can_miss={s['can_miss']}, must_attend_in_a_row={s['must_attend']}"
        )
    return "\n".join(lines)
