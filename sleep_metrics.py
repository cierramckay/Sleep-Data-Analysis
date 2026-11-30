from math import isclose


def summarize_night(annotations, stage_map):
    """Return sleep duration, awakenings, and WASO from scored annotations."""
    intervals = sorted(
        (float(onset), float(duration), stage_map.get(description))
        for onset, duration, description in zip(
            annotations.onset, annotations.duration, annotations.description
        )
        if duration > 0
    )

    sleep_indices = [
        index
        for index, (_, _, stage) in enumerate(intervals)
        if stage is not None and stage > 0
    ]

    if not sleep_indices:
        return {
            "total_sleep_minutes": 0.0,
            "awakenings": None,
            "waso_minutes": None,
        }

    first_sleep = sleep_indices[0]
    last_sleep = sleep_indices[-1]

    sleep_seconds = 0.0
    awake_seconds = 0.0
    awakenings = 0
    previous_wake_end = None

    for onset, duration, stage in intervals[first_sleep:last_sleep + 1]:
        if stage == 0:
            continues_wake = (
                previous_wake_end is not None
                and isclose(onset, previous_wake_end, rel_tol=0, abs_tol=0.001)
            )
            if not continues_wake:
                awakenings += 1

            awake_seconds += duration
            previous_wake_end = onset + duration
        else:
            previous_wake_end = None
            if stage is not None:
                sleep_seconds += duration

    return {
        "total_sleep_minutes": sleep_seconds / 60,
        "awakenings": awakenings,
        "waso_minutes": awake_seconds / 60,
    }