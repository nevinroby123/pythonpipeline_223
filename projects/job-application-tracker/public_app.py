"""Read-only public demo using fictional sample applications only."""

from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

SAMPLE_FILE = Path(__file__).parent / "sample_applications.csv"
STATUSES = ["Saved", "Applied", "Assessment", "Interview", "Offer", "Rejected", "Withdrawn"]

st.set_page_config(page_title="Job Application Tracker Demo", page_icon="📌", layout="wide")
st.title("Job Application Tracker")
st.caption("A practical dashboard for keeping a job search organized.")
st.info("Public demo: fictional sample data only. This page does not accept or save personal application details.")

applications = pd.read_csv(SAMPLE_FILE)
for column in ["applied_date", "follow_up_date"]:
    applications[column] = pd.to_datetime(applications[column], errors="coerce").dt.date

today = date.today()
active = applications[~applications["status"].isin(["Rejected", "Withdrawn"])]
due = active[active["follow_up_date"].notna() & (active["follow_up_date"] <= today)]
upcoming = active[
    active["follow_up_date"].notna()
    & (active["follow_up_date"] > today)
    & (active["follow_up_date"] <= today + timedelta(days=7))
].sort_values("follow_up_date")

metrics = st.columns(4)
metrics[0].metric("Applications", len(applications))
metrics[1].metric("Active", len(active))
metrics[2].metric("Follow-ups due", len(due))
metrics[3].metric("Interviews / offers", applications["status"].isin(["Interview", "Offer"]).sum())

left, right = st.columns([1.2, 1])
with left:
    st.subheader("Application stages")
    stage_counts = (
        applications["status"].value_counts().reindex(STATUSES, fill_value=0)
        .rename_axis("Stage").reset_index(name="Applications")
    )
    chart = px.bar(
        stage_counts[stage_counts["Applications"] > 0],
        x="Applications", y="Stage", orientation="h", color="Stage",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    chart.update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(chart, use_container_width=True)

with right:
    st.subheader("Follow-ups this week")
    if not due.empty:
        st.warning(f"{len(due)} follow-up(s) due or overdue.")
    if due.empty and upcoming.empty:
        st.success("No follow-ups due this week.")
    else:
        followups = pd.concat([due, upcoming]).drop_duplicates()
        followups = followups[["company", "role", "status", "follow_up_date"]].copy()
        followups["Reminder"] = followups["follow_up_date"].apply(
            lambda day: "Due" if day <= today else "Upcoming"
        )
        followups["follow_up_date"] = followups["follow_up_date"].astype(str)
        st.dataframe(followups, hide_index=True, use_container_width=True)

st.subheader("Explore the sample applications")
stage_filter = st.multiselect("Filter by stage", STATUSES, default=STATUSES)
search = st.text_input("Search sample company or role")
visible = applications[applications["status"].isin(stage_filter)].copy()
if search.strip():
    matches = (
        visible["company"].str.contains(search, case=False, na=False)
        | visible["role"].str.contains(search, case=False, na=False)
    )
    visible = visible[matches]

display = visible[["company", "role", "status", "applied_date", "follow_up_date", "job_url"]].copy()
display["applied_date"] = display["applied_date"].astype(str)
display["follow_up_date"] = display["follow_up_date"].astype(str).replace("NaT", "")
st.dataframe(
    display,
    hide_index=True,
    use_container_width=True,
    column_config={
        "company": st.column_config.TextColumn("Company"),
        "role": st.column_config.TextColumn("Role"),
        "status": st.column_config.TextColumn("Stage"),
        "applied_date": st.column_config.TextColumn("Applied"),
        "follow_up_date": st.column_config.TextColumn("Follow up"),
        "job_url": st.column_config.LinkColumn("Job listing", display_text="Example link"),
    },
)
st.caption("All names and application records shown here are fictional examples.")
