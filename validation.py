"""Input checks common to the two network scripts."""


def validate_header(lines):
    if len(lines) < 2:
        raise ValueError("Expected user and connection counts")
    users, connections = map(int, lines[:2])
    if users < 0 or connections != len(lines) - 2:
        raise ValueError("Invalid user count or inconsistent connection count")
    return users


def validate_target(target):
    if not 0 <= target <= 100:
        raise ValueError("Target must be a percentage between 0 and 100")
