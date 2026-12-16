"""A local-first dashboard for tracking job applications and follow-ups."""

from pathlib import Path
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_DIR = Path(__file__).parent
DATA_FILE = PROJECT_DIR / "applications.csv"
SAMPLE_FILE = PROJECT_DIR / "sample_applications.csv"
STATUSES = ["Saved", "Applied", "Assessment", "Interview", "Offer", "Rejected", "Withdrawn"]
COLUMNS = ["company", "role", "status", "applied_date", "follow_up_date", "job_url", "notes"]

st.set_page_config(page_title="Job Application Tracker", page_icon="📌", layout="wide")


def load_applications():
    """Load the personal CSV, creating it from sample rows on first run."""
    if not DATA_FILE.exists():
        DATA_FILE.write_text(SAMPLE_FILE.read_text(encoding="utf-8"), encoding="utf-8")
    applications = pd.read_csv(DATA_FILE)
    for column in COLUMNS:
        if column not in applications.columns:
            applications[column] = ""
    applications = applications[COLUMNS].fillna("")
    for column in ["applied_date", "follow_up_date"]:
        applications[column] = pd.to_datetime(applications[column], errors="coerce").dt.date
    return applications


def save_applications(applications):
    """Save tracker changes to the local CSV file."""
    saved = applications.copy()
    for column in ["applied_date", "follow_up_date"]:
        saved[column] = pd.to_datetime(saved[column], errors="coerce").dt.strftime("%Y-%m-%d")
    saved.to_csv(DATA_FILE, index=False)


def days_since_applied(applied_date):
    """Return the number of days since an application was submitted."""
    if pd.isna(applied_date):
        return None
    return (date.today() - applied_date).days


st.title("Job Application Tracker")
st.caption("Keep applications, interviews, and follow-ups organized in one private, local tracker.")
st.info("Your tracker is saved in applications.csv on this device. The included sample rows are fictional.")

applications = load_applications()
today = date.today()
active = applications[~applications["status"].isin(["Rejected", "Withdrawn"])]
due_followups = active[
    active["follow_up_date"].notna()
    & (active["follow_up_date"] <= today)
]
interviews = applications[applications["status"] == "Interview"]
offers = applications[applications["status"] == "Offer"]

metric_columns = st.columns(4)
metric_columns[0].metric("Applications", len(applications))
metric_columns[1].metric("Active", len(active))
metric_columns[2].metric("Follow-ups due", len(due_followups))
metric_columns[3].metric("Interviews / offers", len(interviews) + len(offers))

left, right = st.columns([1.3, 1])
with left:
    st.subheader("Application stages")
    if applications.empty:
        st.write("Add an application to see your progress.")
    else:
        stage_counts = (
            applications["status"]
            .value_counts()
            .reindex(STATUSES, fill_value=0)
            .rename_axis("Stage")
            .reset_index(name="Applications")
        )
        chart = px.bar(
            stage_counts[stage_counts["Applications"] > 0],
            x="Applications",
            y="Stage",
            orientation="h",
            color="Stage",
            color_discrete_sequence=px.colors.qualitative.Safe,
        )
        chart.update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(chart, use_container_width=True)

with right:
    st.subheader("Next follow-ups")
    if due_followups.empty:
        st.success("No follow-ups are due. Add a follow-up date when you apply.")
    else:
        upcoming = due_followups[["company", "role", "follow_up_date"]].copy()
        upcoming["follow_up_date"] = upcoming["follow_up_date"].astype(str)
        st.dataframe(upcoming, hide_index=True, use_container_width=True)

st.subheader("Your applications")
status_filter = st.multiselect("Filter by stage", STATUSES, default=STATUSES)
search = st.text_input("Search company or role")
visible = applications[applications["status"].isin(status_filter)].copy()
if search.strip():
    matching = (
        visible["company"].str.contains(search, case=False, na=False)
        | visible["role"].str.contains(search, case=False, na=False)
    )
    visible = visible[matching]

edited = st.data_editor(
    visible,
    hide_index=True,
    use_container_width=True,
    num_rows="dynamic",
    column_config={
        "company": st.column_config.TextColumn("Company", required=True),
        "role": st.column_config.TextColumn("Role", required=True),
        "status": st.column_config.SelectboxColumn("Stage", options=STATUSES, required=True),
        "applied_date": st.column_config.DateColumn("Applied", format="YYYY-MM-DD"),
        "follow_up_date": st.column_config.DateColumn("Follow up", format="YYYY-MM-DD"),
        "job_url": st.column_config.LinkColumn("Job link", display_text="Open listing"),
        "notes": st.column_config.TextColumn("Notes", width="large"),
    },
    key="applications_editor",
)
if st.button("Save tracker changes", type="primary"):
    # Keep rows hidden by filters and replace only the rows shown in the editor.
    hidden = applications[~applications.index.isin(visible.index)]
    edited = edited.dropna(subset=["company", "role"])
    save_applications(pd.concat([hidden, edited], ignore_index=True)[COLUMNS])
    st.success("Your tracker has been saved on this device.")
    st.rerun()

with st.expander("Add an application"):
    with st.form("add_application", clear_on_submit=True):
        company = st.text_input("Company", max_chars=100)
        role = st.text_input("Role", max_chars=120)
        stage = st.selectbox("Stage", STATUSES, index=1)
        applied_on = st.date_input("Application date", value=today)
        follow_up = st.date_input("Follow-up date (optional)", value=None)
        job_url = st.text_input("Job listing link")
        notes = st.text_area("Private notes", max_chars=1000)
        submitted = st.form_submit_button("Add to tracker")
        if submitted:
            if not company.strip() or not role.strip():
                st.error("Enter both a company and a role.")
            else:
                new_row = pd.DataFrame([{
                    "company": company.strip(),
                    "role": role.strip(),
                    "status": stage,
                    "applied_date": applied_on,
                    "follow_up_date": follow_up,
                    "job_url": job_url.strip(),
                    "notes": notes.strip(),
                }])
                save_applications(pd.concat([applications, new_row], ignore_index=True)[COLUMNS])
                st.success(f"Added {role.strip()} at {company.strip()}.")
                st.rerun()

csv_data = applications.copy()
for date_column in ["applied_date", "follow_up_date"]:
    csv_data[date_column] = pd.to_datetime(csv_data[date_column], errors="coerce").dt.strftime("%Y-%m-%d")
st.download_button(
    "Download a backup CSV",
    data=csv_data.to_csv(index=False).encode("utf-8"),
    file_name="job_applications_backup.csv",
    mime="text/csv",
)

with st.expander("How it works"):
    st.markdown(
        "- Add a role and update its stage as you move through the hiring process.\n"
        "- Set a follow-up date to see overdue items at the top of your workflow.\n"
        "- Use the table editor to update or remove rows, then save your changes.\n"
        "- Your personal CSV stays on the computer running this app; back it up with the download button."
    )
