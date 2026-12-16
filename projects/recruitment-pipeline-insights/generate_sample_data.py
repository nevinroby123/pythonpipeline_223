"""Create a deterministic, anonymized demo event history for the dashboard."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path


OUTPUT = Path(__file__).with_name("application_events.csv")
RANDOM = random.Random(42)
ROLES = ["Data Analyst", "Software Engineer", "Product Designer", "Customer Success Manager"]
SOURCES = ["Referral", "LinkedIn", "Company Careers", "Job Board", "Recruitment Agency"]
STAGES = ["Applied", "Screening", "Interview", "Final Interview", "Offer"]


def make_candidate_events(application_number, today):
    """Return the stage history for one synthetic application."""
    role = RANDOM.choice(ROLES)
    source = RANDOM.choices(SOURCES, weights=[24, 30, 18, 20, 8])[0]
    applied = today - timedelta(days=RANDOM.randint(5, 120))
    current_date = applied
    events = []

    def add(stage):
        events.append({
            "application_id": f"APP-{application_number:04d}",
            "candidate_id": f"CAND-{application_number:04d}",
            "role": role,
            "source": source,
            "stage": stage,
            "changed_at": current_date.isoformat(),
        })

    add("Applied")
    progression = [0.78, 0.72, 0.58, 0.72]
    for index, stage in enumerate(STAGES[1:]):
        if RANDOM.random() > progression[index]:
            if RANDOM.random() < 0.78:
                rejection_date = current_date + timedelta(days=RANDOM.randint(1, 5))
                if rejection_date <= today:
                    current_date = rejection_date
                    add("Rejected")
            break
        next_date = current_date + timedelta(days=RANDOM.randint(2, 12))
        if next_date > today:
            break
        current_date = next_date
        add(stage)
        if stage == "Offer":
            if RANDOM.random() < 0.68:
                hire_date = current_date + timedelta(days=RANDOM.randint(1, 7))
                if hire_date <= today:
                    current_date = hire_date
                    add("Hired")
            elif RANDOM.random() < 0.75:
                rejection_date = current_date + timedelta(days=RANDOM.randint(1, 7))
                if rejection_date <= today:
                    current_date = rejection_date
                    add("Rejected")
            break
    return events


def main():
    """Write 120 synthetic applications with realistic stage histories."""
    today = date.today()
    all_events = []
    for application_number in range(1, 121):
        all_events.extend(make_candidate_events(application_number, today))

    with OUTPUT.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=[
            "application_id", "candidate_id", "role", "source", "stage", "changed_at"
        ])
        writer.writeheader()
        writer.writerows(all_events)
    print(f"Wrote {len(all_events)} stage events for 120 synthetic applications to {OUTPUT}")


if __name__ == "__main__":
    main()
