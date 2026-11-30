import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import os

from analysis import *

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Sleep EEG Analysis Dashboard",
    layout="wide"
)

st.title("Sleep EEG Analysis Dashboard")

# --------------------------------------------------
# DATA FOLDER
# --------------------------------------------------

DATA_FOLDER = (
    r"C:\Users\cierr\Documents\BME_PYTH"
    r"\sleep_final"
    r"\sleep-edf-database-expanded-1.0.0"
    r"\sleep-cassette"
)

# --------------------------------------------------
# FIND ALL PSG / HYPNOGRAM PAIRS
# --------------------------------------------------

subjects = {}

try:

    files = os.listdir(DATA_FOLDER)

    psg_files = [
        f for f in files
        if f.endswith("-PSG.edf")
    ]

    hyp_files = [
        f for f in files
        if "Hypnogram.edf" in f
    ]

    for psg in psg_files:

        subject = psg[:6]

        matching_hyp = None

        for hyp in hyp_files:

            if hyp.startswith(subject):

                matching_hyp = hyp
                break

        if matching_hyp:

            subjects[subject] = {
                "psg": os.path.join(
                    DATA_FOLDER,
                    psg
                ),
                "hyp": os.path.join(
                    DATA_FOLDER,
                    matching_hyp
                )
            }

except Exception as e:

    st.error(
        f"Could not read dataset folder.\n\n{e}"
    )
    st.stop()

# --------------------------------------------------
# LIMIT DROPDOWN SIZE (OPTIONAL)
# --------------------------------------------------

# Comment out if you want every subject

example_subjects = [
    "SC4001",
    "SC4002",
    "SC4011",
    "SC4012",
    "SC4021",
    "SC4022",
    "SC4031",
    "SC4032"
]

subjects = {
    k: v
    for k, v in subjects.items()
    if k in example_subjects
}

# --------------------------------------------------
# CHECK SUBJECTS FOUND
# --------------------------------------------------

if len(subjects) == 0:

    st.error(
        "No valid PSG/Hypnogram pairs found."
    )

    st.stop()

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("Analysis Controls")

selected_subject = st.sidebar.selectbox(
    "Select Subject",
    sorted(subjects.keys())
)

psg_file = subjects[selected_subject]["psg"]
hyp_file = subjects[selected_subject]["hyp"]

st.sidebar.markdown("---")

st.sidebar.write(
    f"Selected: {selected_subject}"
)

analyze_button = st.sidebar.button(
    "Analyze"
)

# --------------------------------------------------
# RUN ANALYSIS
# --------------------------------------------------

if analyze_button:

    valid = validate_files(
        psg_file,
        hyp_file
    )

    if not valid:

        st.error(
            "Selected files failed validation."
        )

        st.stop()

    with st.spinner(
        "Analyzing sleep data..."
    ):

        raw, annotations = load_sleep_data(
            psg_file,
            hyp_file
        )

        hyp_data = create_hypnogram(
            annotations
        )

        metrics = compute_sleep_metrics(
            annotations,
            hyp_data
        )

    # --------------------------------------------------
    # SUCCESS MESSAGE
    # --------------------------------------------------

    st.success(
        f"Analysis complete for {selected_subject}"
    )

    # --------------------------------------------------
    # SUMMARY
    # --------------------------------------------------

    st.header("Nightly Summary")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Sleep Time",
        f"{metrics['total_sleep']:.1f} min"
    )

    c2.metric(
        "Awakenings",
        metrics["awakenings"]
    )

    c3.metric(
        "WASO",
        f"{metrics['waso']:.1f} min"
    )

    # --------------------------------------------------
    # QUALITY SCORE
    # --------------------------------------------------

    score = 100

    if metrics["total_sleep"] < 420:
        score -= 15

    if metrics["awakenings"] > 5:
        score -= 10

    if metrics["waso"] > 30:
        score -= 10

    score = max(0, score)

    st.header("Sleep Quality")

    st.metric(
        "Quality Score",
        f"{score}/100"
    )

    # --------------------------------------------------
    # TABS
    # --------------------------------------------------

    tab1, tab2 = st.tabs(
        [
            "Current Night",
            "History"
        ]
    )

    # ==================================================
    # CURRENT NIGHT TAB
    # ==================================================

    with tab1:

        st.subheader("Hypnogram")

        fig, ax = plt.subplots(
            figsize=(14, 4)
        )

        ax.step(
            np.arange(len(hyp_data)),
            hyp_data,
            where="post",
            linewidth=1.8,
            color="purple"
        )

        ax.invert_yaxis()

        ax.set_yticks(
            [0, 1, 2, 3, 4]
        )

        ax.set_yticklabels(
            [
                "Wake",
                "N1",
                "N2",
                "N3",
                "REM"
            ]
        )

        ax.set_xlabel(
            "30-Second Epochs"
        )

        ax.set_ylabel(
            "Sleep Stage"
        )

        ax.grid(True)

        st.pyplot(fig)

        # ----------------------------------------------
        # STAGE DURATIONS
        # ----------------------------------------------

        st.subheader(
            "Time Spent in Each Sleep Stage"
        )

        fig2, ax2 = plt.subplots(
            figsize=(8, 4)
        )

        stages = sorted(
            metrics["stage_minutes"].keys()
        )

        durations = [
            metrics["stage_minutes"][s]
            for s in stages
        ]

        labels = [
            stage_labels[s]
            for s in stages
        ]

        bars = ax2.bar(
            labels,
            durations,
            color="steelblue"
        )

        ax2.set_ylabel(
            "Minutes"
        )

        ax2.set_title(
            "Sleep Stage Duration"
        )

        for bar in bars:

            height = bar.get_height()

            ax2.text(
                bar.get_x()
                + bar.get_width() / 2,
                height,
                f"{height:.1f}",
                ha="center",
                va="bottom"
            )

        st.pyplot(fig2)

        # ----------------------------------------------
        # DETAILED SUMMARY
        # ----------------------------------------------

        st.subheader(
            "Detailed Sleep Metrics"
        )

        for stage in stages:

            st.write(
                f"{stage_labels[stage]}: "
                f"{metrics['stage_minutes'][stage]:.1f} min"
            )

    # ==================================================
    # HISTORY TAB
    # ==================================================

    with tab2:

        st.subheader(
            "Patient Comparison"
        )

        compare_subject = st.selectbox(
            "Select Subject to Compare",
            sorted(subjects.keys()),
            index=1 if len(subjects) > 1 else 0
        )

        if compare_subject != selected_subject:

            compare_psg = subjects[
                compare_subject
            ]["psg"]

            compare_hyp = subjects[
                compare_subject
            ]["hyp"]

            raw2, annotations2 = load_sleep_data(
                compare_psg,
                compare_hyp
            )

            hyp_data2 = create_hypnogram(
                annotations2
            )

            metrics2 = compute_sleep_metrics(
                annotations2,
                hyp_data2
            )

            score2 = 100

            if metrics2["total_sleep"] < 420:
                score2 -= 15

            if metrics2["awakenings"] > 5:
                score2 -= 10

            if metrics2["waso"] > 30:
                score2 -= 10

            # ----------------------------------
            # COMPARISON METRICS
            # ----------------------------------

            st.markdown("### Summary Comparison")

            c1, c2 = st.columns(2)

            with c1:

                st.write(
                    f"**{selected_subject}**"
                )

                st.metric(
                    "Total Sleep Time",
                    f"{metrics['total_sleep']:.1f} min"
                )

                st.metric(
                    "Awakenings",
                    metrics["awakenings"]
                )

                st.metric(
                    "WASO",
                    f"{metrics['waso']:.1f} min"
                )

                st.metric(
                    "Quality Score",
                    score
                )

            with c2:

                st.write(
                    f"**{compare_subject}**"
                )

                st.metric(
                    "Total Sleep Time",
                    f"{metrics2['total_sleep']:.1f} min"
                )

                st.metric(
                    "Awakenings",
                    metrics2["awakenings"]
                )

                st.metric(
                    "WASO",
                    f"{metrics2['waso']:.1f} min"
                )

                st.metric(
                    "Quality Score",
                    score2
                )

            # ----------------------------------
            # STAGE COMPARISON GRAPH
            # ----------------------------------

            st.markdown(
                "### Sleep Stage Comparison"
            )

            stages = [0, 1, 2, 3, 4]

            values1 = [
                metrics["stage_minutes"].get(
                    s,
                    0
                )
                for s in stages
            ]

            values2 = [
                metrics2["stage_minutes"].get(
                    s,
                    0
                )
                for s in stages
            ]

            labels = [
                stage_labels[s]
                for s in stages
            ]

            x = np.arange(len(labels))
            width = 0.35

            fig3, ax3 = plt.subplots(
                figsize=(10, 5)
            )

            ax3.bar(
                x - width/2,
                values1,
                width,
                label=selected_subject
            )

            ax3.bar(
                x + width/2,
                values2,
                width,
                label=compare_subject
            )

            ax3.set_ylabel(
                "Minutes"
            )

            ax3.set_title(
                "Sleep Stage Duration Comparison"
            )

            ax3.set_xticks(x)

            ax3.set_xticklabels(
                labels
            )

            ax3.legend()

            st.pyplot(fig3)

            # ----------------------------------
            # COMBINED AVERAGES
            # ----------------------------------

            st.markdown(
                "### Combined Average Sleep Profile"
            )

            averages = []

            for s in stages:

                avg = (
                    metrics["stage_minutes"].get(
                        s,
                        0
                    )
                    +
                    metrics2["stage_minutes"].get(
                        s,
                        0
                    )
                ) / 2

                averages.append(avg)

            fig4, ax4 = plt.subplots(
                figsize=(8, 4)
            )

            bars = ax4.bar(
                labels,
                averages,
                color="purple"
            )

            ax4.set_ylabel(
                "Average Minutes"
            )

            ax4.set_title(
                "Average Sleep Architecture"
            )

            for bar in bars:

                height = bar.get_height()

                ax4.text(
                    bar.get_x()
                    + bar.get_width()/2,
                    height,
                    f"{height:.1f}",
                    ha="center"
                )

            st.pyplot(fig4)

            combined_tst = (
                metrics["total_sleep"]
                +
                metrics2["total_sleep"]
            ) / 2

            combined_waso = (
                metrics["waso"]
                +
                metrics2["waso"]
            ) / 2

            combined_awakenings = (
                metrics["awakenings"]
                +
                metrics2["awakenings"]
            ) / 2

            st.markdown(
                "### Combined Averages"
            )

            a1, a2, a3 = st.columns(3)

            a1.metric(
                "Average Sleep Time",
                f"{combined_tst:.1f} min"
            )

            a2.metric(
                "Average WASO",
                f"{combined_waso:.1f} min"
            )

            a3.metric(
                "Average Awakenings",
                f"{combined_awakenings:.1f}"
            )

        else:

            st.warning(
                "Select a different subject for comparison."
            )