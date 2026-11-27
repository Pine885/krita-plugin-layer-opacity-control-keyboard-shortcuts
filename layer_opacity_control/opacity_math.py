import math

OPACITY_MIN = 0
OPACITY_MAX = 255
PERCENT_MIN = 0
PERCENT_MAX = 100


def round_half_up(value):
    return int(math.floor(value + 0.5))


def opacity_to_percent(opacity):
    return round_half_up(opacity * 100.0 / OPACITY_MAX)


def percent_to_opacity(percent):
    return round_half_up(percent * OPACITY_MAX / 100.0)


def compute_new_opacity(current_opacity, delta, increment_percent):
    current_percent = opacity_to_percent(current_opacity)
    new_percent = current_percent + delta * increment_percent
    new_percent = max(PERCENT_MIN, min(PERCENT_MAX, new_percent))
    return percent_to_opacity(new_percent)


def legacy_units_to_percent(old_units):
    old_units = max(1, min(OPACITY_MAX, int(old_units)))
    percent = round_half_up(old_units * 100.0 / OPACITY_MAX)
    return max(1, min(PERCENT_MAX, percent))
