import mne
import numpy as np

mne.set_log_level("WARNING")

stage_map = {
    "Sleep stage W": 0,
    "Sleep stage 1": 1,
    "Sleep stage 2": 2,
    "Sleep stage 3": 3,
    "Sleep stage 4": 3,
    "Sleep stage R": 4
}

stage_labels = {
    0: "Wake",
    1: "N1",
    2: "N2",
    3: "N3",
    4: "REM"
}

def validate_files(psg_path, hyp_path):

    try:
        raw = mne.io.read_raw_edf(
            psg_path,
            preload=False
        )

        annotations = mne.read_annotations(
            hyp_path
        )

        return True

    except Exception as e:

        return False

def load_sleep_data(
        psg_path,
        hyp_path):

    raw = mne.io.read_raw_edf(
        psg_path,
        preload=True
    )

    annotations = mne.read_annotations(
        hyp_path
    )

    raw.set_annotations(
        annotations
    )

    raw.pick(["EEG Fpz-Cz"])

    return raw, annotations

def create_hypnogram(
        annotations):

    hyp_data = []

    for desc, dur in zip(
            annotations.description,
            annotations.duration):

        if desc not in stage_map:
            continue

        epochs = int(dur / 30)

        hyp_data.extend(
            [stage_map[desc]]
            * epochs
        )

    return np.array(hyp_data)

def compute_sleep_metrics(
        annotations,
        hyp_data):

    stage_minutes = {}

    for desc, dur in zip(
            annotations.description,
            annotations.duration):

        if desc not in stage_map:
            continue

        stage = stage_map[desc]

        stage_minutes[stage] = (
            stage_minutes.get(stage, 0)
            + dur / 60
        )

    total_sleep = sum(
        stage_minutes.get(s, 0)
        for s in [1,2,3,4]
    )

    awakenings = 0

    for i in range(
            1,
            len(hyp_data)):

        if (
            hyp_data[i] == 0
            and
            hyp_data[i-1] > 0
        ):
            awakenings += 1

    sleep_epochs = np.where(
        hyp_data > 0
    )[0]

    first_sleep = sleep_epochs[0]
    last_sleep = sleep_epochs[-1]

    sleep_period = hyp_data[
        first_sleep:last_sleep
    ]

    waso_epochs = np.sum(
        sleep_period == 0
    )

    waso_minutes = (
        waso_epochs * 30 / 60
    )

    return {
        "total_sleep": total_sleep,
        "awakenings": awakenings,
        "waso": waso_minutes,
        "stage_minutes": stage_minutes
    }

