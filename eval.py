"""Measures how often the advisor answers correctly. Run: python eval.py"""
import os
import re

from advisor import ask_advisor, get_client
from core import attendance_status

MINIMUM = 75
SUBJECTS = {
    "DBMS": {"attended": 18, "total": 20},
    "OS": {"attended": 12, "total": 20},
    "Maths": {"attended": 15, "total": 18},
    "Networks": {"attended": 9, "total": 10},
    "Python": {"attended": 22, "total": 30},
}

NEGATIVE = re.compile(r"nahi|nahin|mat |na ", re.I)


def build_tests():
    tests = []
    for name, d in SUBJECTS.items():
        s = attendance_status(d["attended"], d["total"], MINIMUM)
        tests.append(
            (f"{name} me kitni classes miss kar sakta hoon?",
             lambda a, n=str(s["can_miss"]): re.search(rf"\b{n}\b", a) is not None,
             f"mentions {s['can_miss']}")
        )
        if s["can_miss"] == 0:
            tests.append(
                (f"Kal {name} ki class skip kar sakta hoon?",
                 lambda a: NEGATIVE.search(a) is not None,
                 "says no")
            )
        else:
            tests.append(
                (f"Kal {name} ki class skip kar sakta hoon?",
                 lambda a: NEGATIVE.search(a) is None or "kar sakte" in a.lower() or "kar sakta" in a.lower(),
                 "says yes")
            )
    lowest = min(SUBJECTS, key=lambda n: SUBJECTS[n]["attended"] / SUBJECTS[n]["total"])
    tests.append(("Sabse kam attendance kis subject me hai?",
                  lambda a: lowest.lower() in a.lower(), f"names {lowest}"))
    return tests


if __name__ == "__main__":
    client = get_client(os.environ["GEMINI_API_KEY"])
    tests = build_tests()
    passed = 0
    for question, check, expected in tests:
        answer = ask_advisor(client, question, SUBJECTS, MINIMUM)
        ok = check(answer)
        passed += ok
        print(f"[{'PASS' if ok else 'FAIL'}] {question}  (expected: {expected})")
        if not ok:
            print("   got:", answer.replace("\n", " ")[:200])
    print(f"\nScore: {passed}/{len(tests)}")
