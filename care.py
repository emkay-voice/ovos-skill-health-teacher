"""Where to call about health – now in teacher-core (ovos_teacher_core.care).

The country's own doctor, out-of-hours line (in Denmark per region),
emergency number for illness and poison line, each with its source and the
day it was checked, live in teacher-core's care.json, so the safety layer and
every teacher about health, the body or teeth give the same numbers. This
module only passes them on, so the rest of the health teacher reads as before.
"""
from ovos_teacher_core.care import DEFAULT_EMERGENCY, care, is_ovos_default, lines, where  # noqa: F401

#: care.json as it is in teacher-core
CARE = care()
