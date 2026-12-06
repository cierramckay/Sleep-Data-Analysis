import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import os
from analysis import *
import json
import plotly.graph_objects as go
from datetime import timedelta

SUBJECT_DB = "subjects.json"

if not os.path.exists(SUBJECT_DB):

    with open(SUBJECT_DB, "w") as f:
        json.dump({}, f)

with open(SUBJECT_DB, "r") as f:

    custom_subjects = json.load(f)

# Paige configuration 
st.set_page_config(
    page_title="Sleep EEG Analysis Dashboard",
    layout="wide"
)
st.markdown("""
<style>

/* Google Font */
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700&display=swap');

/* ==========================
   MAIN APP
   ========================== */

.stApp {
    background: linear-gradient(
        180deg,
        #141024 0%,
        #1c1535 50%,
        #2a1f4d 100%
    );
    color: #F4EEFF;
    font-family: 'Nunito', sans-serif;
}

/* ==========================
   HEADERS
   ========================== */

h1 {
    color: #DCB8FF !important;
    text-align: center;
    font-size: 3rem !important;
    font-weight: 700 !important;
}

h2, h3, h4 {
    color: #E3C6FF !important;
}

/* ==========================
   SIDEBAR
   ========================== */

section[data-testid="stSidebar"] {
    background-color: #201739;
}

section[data-testid="stSidebar"] * {
    color: #F4EEFF !important;
}

/* ==========================
   BUTTONS
   ========================== */

.stButton > button {
    background-color: #9D6EFF !important;
    color: white !important;
    border-radius: 15px;
    border: none;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #B389FF !important;
}

/* ==========================
   FILE UPLOADER
   ========================== */

[data-testid="stFileUploader"] * {
    color: #F4EEFF !important;
}

[data-testid="stFileUploader"] button {
    background-color: #9D6EFF !important;
    color: white !important;
    border-radius: 12px;
}

/* ==========================
   TEXT INPUTS
   ========================== */

.stTextInput input {
    border-radius: 12px;
    background-color: #312452;
    color: white !important;
}

/* ==========================
   DROPDOWNS
   ========================== */

.stSelectbox div[data-baseweb="select"] {
    background-color: #312452;
    border-radius: 12px;
}

.stSelectbox * {
    color: white !important;
}

/* ==========================
   METRIC CARDS
   ========================== */

[data-testid="metric-container"] {
    background: linear-gradient(
        135deg,
        #302050,
        #44306F
    );
    border-radius: 18px;
    padding: 15px;
    box-shadow: 0px 4px 12px rgba(0,0,0,.3);
}

[data-testid="metric-container"] * {
    color: white !important;
}

[data-testid="stMetricLabel"] {
    color: #DDB6FF !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-weight: 700 !important;
    text-shadow: 0px 0px 8px rgba(200,162,255,0.35);
}

/* Metric rating text */
[data-testid="stMetricDelta"] {
    color: #7C5AA6 !important;
    font-weight: 700 !important;
}

/* Metric rating text children */
[data-testid="stMetricDelta"] * {
    color: #DDB6FF !important;
}

/* ==========================
   EXPANDERS
   ========================== */

.streamlit-expanderHeader {
    background-color: rgba(255,255,255,0.05);
    border-radius: 10px;
}

.streamlit-expanderContent {
    color: #F4EEFF !important;
}

/* ==========================
   TABS
   ========================== */

/* TAB BUTTONS */

button[data-baseweb="tab"] {
    background-color: #4B3A72 !important;
    color: #F8F5FF !important;
    font-weight: 700 !important;

    border-radius: 15px 15px 0px 0px;
    padding: 12px 24px;
    margin-right: 8px;
}

/* ACTIVE TAB */

button[data-baseweb="tab"][aria-selected="true"] {

    background-color: #B388FF !important;
    color: #FFFFFF !important;
}

/* INACTIVE TAB */

button[data-baseweb="tab"][aria-selected="false"] {

    background-color: #5B4A82 !important;
    color: #E3C6FF !important;
}

/* FORCE TEXT COLOR */

button[data-baseweb="tab"] p,
button[data-baseweb="tab"] div,
button[data-baseweb="tab"] span {

    color: inherit !important;

    font-weight: 700 !important;
}

/* ==========================
   ALERTS
   ========================== */

.stAlert {
    border-radius: 15px;
}

</style>
""", unsafe_allow_html=True)


st.markdown(
    """
    <h1>✨ Sleep EEG Analysis Dashboard ✨</h1>
    """,
    unsafe_allow_html=True
)

# Data folder
DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Find all PSG / hypnogram pairs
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

custom_folder = os.path.join(
    DATA_FOLDER,
    "custom_subjects"
)

if os.path.exists(custom_folder):
    custom_files = os.listdir(
        custom_folder
    )
    psg_files = [
        f for f in custom_files
        if f.endswith("-PSG.edf")
    ]
    hyp_files = [
        f for f in custom_files
        if "Hypnogram.edf" in f
    ]
    for psg in psg_files:
        subject = psg.split("-")[0]
        for hyp in hyp_files:
            if hyp.split("-")[0] == subject:
                subjects[subject] = {
                    "psg": os.path.join(
                        custom_folder,
                        psg
                    ),
                    "hyp": os.path.join(
                        custom_folder,
                        hyp
                    )
                }
subjects.update(custom_subjects)

# Subjects found check
if len(subjects) == 0:
    st.error(
        "No valid PSG/Hypnogram pairs found."
    )
    st.stop()

# Sidebar
st.sidebar.title("Analysis Controls")
st.sidebar.markdown("---")
st.sidebar.subheader("Add New Subject")

custom_name = st.sidebar.text_input(
    "Subject Name"
)
uploaded_psg = st.sidebar.file_uploader(
    "Upload Polysomnography (PSG)",
    type=["edf"],
    key="upload_psg"
)
uploaded_hyp = st.sidebar.file_uploader(
    "Upload Hypnogram",
    type=["edf"],
    key="upload_hyp"
)
if st.sidebar.button("Add Subject"):
    if custom_name and uploaded_psg and uploaded_hyp:
        upload_dir = os.path.join(
            DATA_FOLDER,
            "custom_subjects"
        )
        os.makedirs(
            upload_dir,
            exist_ok=True
        )
        psg_path = os.path.join(
            upload_dir,
            f"{custom_name}_psg.edf"
        )
        hyp_path = os.path.join(
            upload_dir,
            f"{custom_name}_hyp.edf"
        )
        with open(psg_path, "wb") as f:
            f.write(uploaded_psg.getbuffer())
        with open(hyp_path, "wb") as f:
            f.write(uploaded_hyp.getbuffer())
        custom_subjects[custom_name] = {
            "psg": psg_path,
            "hyp": hyp_path
        }
        with open(SUBJECT_DB, "w") as f:
            json.dump(
                custom_subjects,
                f,
                indent=4
            )
        st.success(
            f"{custom_name} added."
        )
        st.rerun()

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

# Run analysis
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

    # Quality score
        st.session_state["nightly_result"] = (
        selected_subject, annotations, metrics
    )

saved_night = st.session_state.get("nightly_result")
if saved_night is not None and saved_night[0] == selected_subject:
    _, annotations, metrics = saved_night

    score = 100

    sleep_hours = metrics["total_sleep"] / 60

    if sleep_hours < 6:
        score -= 20

    elif sleep_hours < 7:
        score -= 10

    if metrics["awakenings"] > 10:
        score -= 15

    elif metrics["awakenings"] > 5:
        score -= 5

    if metrics["waso"] > 60:
        score -= 20

    elif metrics["waso"] > 30:
        score -= 10

    score = max(score, 0)

    # Nightly Summary
    if selected_subject in custom_subjects:
        display_name = selected_subject[:1].upper() + selected_subject[1:]
        st.header(f"Hi, {display_name}")
        st.caption("Here’s your sleep summary.")
    else:
        st.header("Nightly Sleep Summary")
        st.caption(f"Recording: {selected_subject}")

    c1, c2, c3, c4 = st.columns(4)

    sleep_hours = metrics["total_sleep"] / 60

    if sleep_hours >= 7:
        sleep_status = "🟢 Good"

    elif sleep_hours >= 6:
        sleep_status = "🟡 Fair"

    else:
        sleep_status = "🔴 Poor"

    c1.metric(
        "Total Sleep Time",
        f"{metrics['total_sleep']:.1f} min",
        sleep_status
    )

    if metrics["awakenings"] <= 3:
        awaken_status = "🟢 Good"

    elif metrics["awakenings"] <= 7:
        awaken_status = "🟡 Moderate"

    else:
        awaken_status = "🔴 Fragmented"
    c2.metric(
        "Awakenings",
        metrics["awakenings"],
        awaken_status
    )

    if metrics["waso"] < 20:
        waso_status = "🟢 Good"

    elif metrics["waso"] < 40:
        waso_status = "🟡 Moderate"

    else:
        waso_status = "🔴 High"

    c3.metric(
        "WASO",
        f"{metrics['waso']:.1f} min",
        waso_status
    )

    if score >80:
        score_status="🟢 Good"
    elif score>60:
        score_status="🟡 Fair"
    else:
        score_status="🔴 Poor"

    c4.metric(
        "Custom Quality Score",
        f"{score}/100",
        score_status
    )

    with st.expander(
        "How is this score calculated?"
    ):

        st.write(
            """
    The Sleep Architecture Score estimates sleep quality
    using several sleep metrics:

    • Total Sleep Time

    • Number of Awakenings

    • Wake After Sleep Onset (WASO)

    Penalties are applied for:
    - Insufficient total sleep
    - Frequent awakenings
    - Long periods of wakefulness after first falling asleep

    Higher values indicate more consolidated sleep.
            """
        )
    with st.expander(
        "What is WASO?"
    ):

        st.write(
            """
    WASO stands for Wake After Sleep Onset.

    It measures the total time spent awake after
    initially falling asleep and before the final awakening.

    Lower WASO values generally indicate less fragmented sleep.
            """
        )

    # Tabs
    tab1, tab2 = st.tabs(
        [
            "Current Night",
            "Comparison"
        ]
    )

    # Current night tab
    with tab1:

        st.subheader("📈 Sleep Hypnogram")
        stage_help = {
            0: "This interval was scored as awake.",
            1: "N1 is the transition from wakefulness into sleep.",
            2: "N2 is an established stage of non-REM sleep.",
            3: "N3 is deep non-REM sleep, also called slow-wave sleep.",
            4: "REM stands for rapid eye movement.",
        }

        line_times, line_stages = [], []
        point_times, point_stages, point_labels = [], [], []
        previous_end = None

        for onset, duration, description in zip(
            annotations.onset, annotations.duration, annotations.description
        ):
            stage = stage_map.get(description)
            epochs = int(duration // 30)
            if stage is None or epochs == 0:
                continue

            if previous_end is not None and abs(onset - previous_end) > 0.001:
                line_times.append(None)
                line_stages.append(None)

            previous_end = onset + 30 * epochs
            line_times.extend([onset / 60, previous_end / 60])
            line_stages.extend([stage, stage])

        
            for epoch in range(epochs):
                start = onset + 30 * epoch
                point_times.append((start + 15) / 60)
                point_stages.append(stage)
                start_time = timedelta(seconds=round(start))
                end_time = timedelta(seconds=round(start + 30))
                point_labels.append(
                    f"{stage_labels[stage]} · {start_time}–{end_time} "
                    "after recording start"
                )

        fig = go.Figure()
        fig.add_scatter(
            x=line_times,
            y=line_stages,
            mode="lines",
            line=dict(color="#70559C", width=2),
            hoverinfo="skip",
        )
        fig.add_scatter(
            x=point_times,
            y=point_stages,
            mode="markers",
            marker=dict(color="#70559C", size=6),
            text=[
                f"<b>{label}</b><br>{stage_help[stage]}"
                for label, stage in zip(point_labels, point_stages)
            ],
            hovertemplate="%{text}<extra></extra>",
        )
        fig.update_layout(
            clickmode="event+select", showlegend=False,
            paper_bgcolor="#F8F5FF", plot_bgcolor="#F8F5FF",
            font_color="#261B39",
        )
        sleep_points = [
            time for time, stage in zip(point_times, point_stages)
            if stage != 0
        ]

        fig.update_xaxes(title_text="Minutes since recording started")

        if sleep_points:
            padding_minutes = 15
            fig.update_xaxes(
                range=[
                    max(0, sleep_points[0] - padding_minutes),
                    sleep_points[-1] + padding_minutes,
                ]
            )
        fig.update_xaxes(title_text="Minutes since recording started")
        fig.update_yaxes(
            tickvals=list(stage_labels),
            ticktext=list(stage_labels.values()),
            range=[4.5, -0.5],
        )

        st.caption("Click a point to see the scored stage and what it means.")
        selection = st.plotly_chart(
            fig, key=f"hypnogram_{selected_subject}",
            on_select="rerun", selection_mode="points", theme=None,
        )
        for point in reversed(selection.selection.points):
            if point["curve_number"] == 1:
                index = point["point_index"]
                st.markdown(f"**{point_labels[index]}**")
                st.write(stage_help[point_stages[index]])
                break

        with st.expander(
                "What is does each sleep stage mean?"
            ):
                st.write(
                    """
**N1 (Stage 1):** The lightest stage of sleep, serving as the transition between wakefulness and sleep.

**N2 (Stage 2):** A stable light-sleep stage where heart rate and body temperature decrease, typically making up the largest portion of the night.

**N3 (Stage 3):** Deep slow-wave sleep that is important for physical recovery, immune function, and restoration.

**REM (Rapid Eye Movement):** The stage most associated with vivid dreaming, memory consolidation, learning, and cognitive processing.

                    """
                )
        # Stage durations
        st.subheader(
            "Time Spent in Each Sleep Stage"
        )

        fig2, ax2 = plt.subplots(
            figsize=(8, 4),
            facecolor="#201739"
        )
        fig2.patch.set_facecolor("#f8f5ff")
        ax2.set_facecolor("#f8f5ff")

        ax2.tick_params(colors="black")

        ax2.xaxis.label.set_color("black")
        ax2.yaxis.label.set_color("black")

        ax2.title.set_color("black")
        stages = sorted(
            metrics["stage_minutes"].keys()
        )
        total_recorded_sleep = sum(
            metrics["stage_minutes"].values()
        )
        stage_percentages = {}

        for stage in stages:

            percentage = (
                metrics["stage_minutes"][stage]
                / total_recorded_sleep
            ) * 100

            stage_percentages[stage] = percentage
        
        durations = [
            metrics["stage_minutes"][s]
            for s in stages
        ]

        labels = [
            stage_labels[s]
            for s in stages
        ]
        colors = [
                    "gray",       # Wake
                    "orange",     # N1
                    "royalblue",  # N2
                    "green",      # N3
                    "purple"      # REM
                ]
           
        bars = ax2.bar(
            labels,
            durations,
            color=colors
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
      
        left_col, right_col = st.columns(2)
        with left_col:

            st.subheader(
                "Composition"
            )

            fig_pct, ax_pct = plt.subplots(
                figsize=(6, 6)
            )

            sizes = [
                stage_percentages[s]
                for s in stages
            ]

            pie_labels = [
                stage_labels[s]
                for s in stages
            ]

            colors = [
                "gray",       # Wake
                "orange",     # N1
                "royalblue",  # N2
                "green",      # N3
                "purple"      # REM
            ]

            ax_pct.pie(
                sizes,
                labels=pie_labels,
                autopct="%1.1f%%",
                colors=colors
            )

            ax_pct.set_title(
                "Sleep Stage Percentages"
            )

            st.pyplot(fig_pct)

        with right_col:

            st.subheader(
                "Numeric Breakdown"
            )

            for stage in stages:

                st.write(
                    f"**{stage_labels[stage]}**"
                )

                st.write(
                    f"Duration: "
                    f"{metrics['stage_minutes'][stage]:.1f} min"
                )

                st.write(
                    f"Percentage: "
                    f"{stage_percentages[stage]:.1f}%"
                )

    # History tab
    with tab2:

        st.subheader(
            "🔍 Patient Comparison"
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

            # Comparison 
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

            # Comparison graph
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
            fig3.patch.set_facecolor("#f8f5ff")
            ax3.set_facecolor("#f8f5ff")

            ax3.tick_params(colors="black")
            ax3.xaxis.label.set_color("black")
            ax3.yaxis.label.set_color("black")
            ax3.title.set_color("black")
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

            # Combine Averages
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
            fig4.patch.set_facecolor("#f8f5ff")
            ax4.set_facecolor("#f8f5ff")

            ax4.tick_params(colors="black")
            ax4.xaxis.label.set_color("black")
            ax4.yaxis.label.set_color("black")
            ax4.title.set_color("black")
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