"""The checks a caller may skip: those that read its environment."""

DOCTOR_SKIPPABLE_CHECKS = frozenset({"credentials", "executables"})
