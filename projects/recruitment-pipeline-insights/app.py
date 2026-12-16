"""Recruitment Pipeline Insights: an interactive hiring funnel dashboard."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


APP_DIR = Path(__file__).parent
SAMPLE_FILE = APP_DIR / "application_events.csv"
REQUIRED_COLUMNS = {
    "application_id", "candidate_id", "role", "source", "stage", "changed_at"
}
STAGES = ["Applied", "Screening", "Interview", "Final Interview", "Offer", "Hired"]
TERMINAL_STAGES = {"Hired", "Rejected"}


st.set_page_config(
    page_title="Recruitment Pipeline Insights",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_events(file_bytes):
    """Load event history, validate its columns, and parse timestamps."""
    from io import BytesIO

    events = pd.read_csv(BytesIO(file_bytes))
    events.columns = events.columns.str.strip().str.lower()
    missing = REQUIRED_COLUMNS - set(events.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))

    for column in ["application_id", "candidate_id", "role", "source", "stage"]:
        events[column] = events[column].astype("string").str.strip()
    events["changed_at"] = pd.to_datetime(events["changed_at"], errors="coerce")
    events = events.dropna(subset=list(REQUIRED_COLUMNS)).copy()
    events = events[events["stage"].isin(STAGES + ["Rejected"])]
    if events.empty:
        raise ValueError("No valid application events were found in the CSV.")
    return events.sort_values(["application_id", "changed_at"])


def summarize_applications(events, today):
    """Collapse each application's event history to its current state."""
    rows = []
    for application_id, history in events.groupby("application_id", sort=False):
        history = history.sort_values("changed_at")
        first_event = history.iloc[0]
        latest_event = history.iloc[-1]
        rows.append({
            "application_id": application_id,
            "candidate_id": latest_event["candidate_id"],
            "role": latest_event["role"],
            "source": latest_event["source"],
            "current_stage": latest_event["stage"],
            "applied_at": first_event["changed_at"],
            "last_changed_at": latest_event["changed_at"],
            "days_in_stage": max(0, (today - latest_event["changed_at"].date()).days),
            "days_to_close": (latest_event["changed_at"] - first_event["changed_at"]).days
            if latest_event["stage"] == "Hired" else None,
        })
    return pd.DataFrame(rows)


def render_dashboard(events):
    """Render filters, hiring metrics, funnel, sourcing, and aging views."""
    today = pd.Timestamp.today().date()
    applications = summarize_applications(events, today)

    st.sidebar.header("Explore the pipeline")
    role_options = sorted(applications["role"].dropna().unique())
    source_options = sorted(applications["source"].dropna().unique())
    selected_roles = st.sidebar.multiselect("Role", role_options, default=role_options)
    selected_sources = st.sidebar.multiselect("Source", source_options, default=source_options)
    first_day = applications["applied_at"].min().date()
    last_day = applications["applied_at"].max().date()
    selected_dates = st.sidebar.date_input(
        "Application date range", value=(first_day, last_day), min_value=first_day, max_value=last_day
    )
    stale_after = st.sidebar.slider("Flag applications after this many days in stage", 3, 21, 7)

    if len(selected_dates) == 2:
        start_date, end_date = selected_dates
    else:
        start_date, end_date = first_day, last_day

    filtered_apps = applications[
        applications["role"].isin(selected_roles)
        & applications["source"].isin(selected_sources)
        & applications["applied_at"].dt.date.between(start_date, end_date)
    ].copy()
    filtered_events = events[events["application_id"].isin(filtered_apps["application_id"])]

    open_apps = filtered_apps[~filtered_apps["current_stage"].isin(TERMINAL_STAGES)]
    hired_apps = filtered_apps[filtered_apps["current_stage"] == "Hired"]
    stale_apps = open_apps[open_apps["days_in_stage"] >= stale_after]
    median_days = hired_apps["days_to_close"].median()

    st.title("Recruitment Pipeline Insights")
    st.caption("A practical view of hiring flow, source quality, and applications that may need attention.")

    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Applications", f"{len(filtered_apps):,}")
    metric2.metric("Active pipeline", f"{len(open_apps):,}")
    metric3.metric("Hires", f"{len(hired_apps):,}")
    metric4.metric("Median days to hire", f"{median_days:.0f}" if pd.notna(median_days) else "—")
    st.info(f"{len(stale_apps)} active application(s) have been in their current stage for {stale_after}+ days.")

    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        st.subheader("Hiring funnel")
        reached = filtered_events.groupby("stage")["application_id"].nunique()
        funnel_rows = [{"Stage": stage, "Applications": int(reached.get(stage, 0))} for stage in STAGES]
        funnel = pd.DataFrame(funnel_rows)
        funnel = funnel[funnel["Applications"] > 0]
        if funnel.empty:
            st.write("No applications match these filters.")
        else:
            figure = px.funnel(funnel, x="Applications", y="Stage", color_discrete_sequence=["#5B6CFF"])
            figure.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=360)
            st.plotly_chart(figure, use_container_width=True)

        st.subheader("Stage conversion")
        conversion_rows = []
        previous_count = None
        for row in funnel_rows:
            count = row["Applications"]
            conversion_rows.append({
                "Stage": row["Stage"],
                "Reached stage": count,
                "Conversion from prior stage": "—" if previous_count in (None, 0)
                else f"{count / previous_count:.0%}",
            })
            previous_count = count
        st.dataframe(pd.DataFrame(conversion_rows), hide_index=True, use_container_width=True)

    with right:
        st.subheader("Source performance")
        source_summary = filtered_apps.groupby("source").agg(
            applications=("application_id", "nunique"),
            hires=("current_stage", lambda stages: int((stages == "Hired").sum())),
        ).reset_index()
        source_summary["hire_rate"] = (
            source_summary["hires"] / source_summary["applications"]
        ).fillna(0)
        source_summary = source_summary.sort_values("applications", ascending=False)
        if source_summary.empty:
            st.write("No source data matches these filters.")
        else:
            figure = px.bar(
                source_summary,
                x="source",
                y="hire_rate",
                text=source_summary["hire_rate"].map(lambda value: f"{value:.0%}"),
                labels={"source": "Source", "hire_rate": "Applications resulting in hire"},
                color_discrete_sequence=["#19A88A"],
            )
            figure.update_yaxes(tickformat=".0%", range=[0, 1])
            figure.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=360)
            st.plotly_chart(figure, use_container_width=True)
            st.dataframe(
                source_summary.assign(hire_rate=source_summary["hire_rate"].map(lambda value: f"{value:.0%}")),
                column_config={"source": "Source", "applications": "Applications", "hires": "Hires", "hire_rate": "Hire rate"},
                hide_index=True,
                use_container_width=True,
            )

    st.subheader("Active applications to review")
    if stale_apps.empty:
        st.success("No active applications have crossed the selected stage-age threshold.")
    else:
        review = stale_apps.sort_values("days_in_stage", ascending=False)[
            ["candidate_id", "role", "current_stage", "source", "days_in_stage", "last_changed_at"]
        ].rename(columns={
            "candidate_id": "Candidate ID",
            "role": "Role",
            "current_stage": "Current stage",
            "source": "Source",
            "days_in_stage": "Days in stage",
            "last_changed_at": "Last update",
        })
        st.dataframe(review, hide_index=True, use_container_width=True)

    with st.expander("How to read these numbers"):
        st.markdown(
            "- **Funnel:** distinct applications that have reached each stage at least once.\n"
            "- **Stage conversion:** applications reaching a stage divided by those reaching the prior stage.\n"
            "- **Hire rate:** hires divided by applications for each source in the selected date range.\n"
            "- **Days to hire:** elapsed calendar days from first application event to the hire event.\n"
            "- **Active applications:** applications whose latest event is not Hired or Rejected.\n\n"
            "These are descriptive signals, not a candidate ranking or a measure of individual merit. "
            "Use them to review process delays and sourcing patterns; always check the underlying context."
        )


def main():
    """Start the dashboard with an uploaded file or the included demo dataset."""
    st.sidebar.markdown("### Data")
    upload = st.sidebar.file_uploader("Upload an application events CSV", type=["csv"])
    source = upload.getvalue() if upload else SAMPLE_FILE.read_bytes()
    st.sidebar.caption("Using the included synthetic demo data." if not upload else "Using your uploaded data.")
    try:
        events = load_events(source)
    except (ValueError, pd.errors.ParserError) as error:
        st.error(f"Could not load this file: {error}")
        st.stop()
    render_dashboard(events)


if __name__ == "__main__":
    main()
