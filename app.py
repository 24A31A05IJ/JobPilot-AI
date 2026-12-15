
import streamlit as st
import pandas as pd

from modules.resume_parser import analyze_resume
from modules.job_search import search_jobs
from modules.job_matcher import rank_jobs

from database.db import (
    init_db,
    add_application,
    get_applications,
    update_application_status,
    delete_application
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="JobPilot AI",
    page_icon="🚀",
    layout="wide"
)

init_db()


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title("🚀 JobPilot AI")

st.subheader(
    "Your Intelligent Off-Campus Job Application Assistant"
)

st.write(
    "Find relevant jobs, analyze your resume, "
    "match opportunities and manage applications."
)

st.divider()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a section",
    [
        "Dashboard",
        "Job Search",
        "Resume Analyzer",
        "Job Matches",
        "Application Tracker"
    ]
)


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.header("📊 Dashboard Overview")

    applications = get_applications()

    total_jobs = len(applications)

    applied_jobs = sum(
        1 for job in applications if job[6] == "Applied"
    )

    interview_jobs = sum(
        1 for job in applications if job[6] == "Interview"
    )

    offer_jobs = sum(
        1 for job in applications if job[6] == "Offer"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Saved Jobs", total_jobs)
    col2.metric("Applied", applied_jobs)
    col3.metric("Interviews", interview_jobs)
    col4.metric("Offers", offer_jobs)

    st.divider()

    st.success("Welcome to JobPilot AI!")

    st.write(
        "Your personal job discovery and application management assistant."
    )

    st.subheader("Quick Navigation")

    st.write("🔎 Search for new job opportunities.")
    st.write("📄 Analyze your resume and identify skills.")
    st.write("🎯 Find jobs matching your resume.")
    st.write("📊 Track saved jobs and application progress.")


# --------------------------------------------------
# JOB SEARCH
# --------------------------------------------------

elif page == "Job Search":

    st.header("🔎 Find Your Dream Job")

    st.write(
        "Search job opportunities from multiple job sources."
    )

    role = st.text_input(
        "Preferred Job Role",
        placeholder="Example: Python Developer"
    )

    source = st.selectbox(
        "Choose Job Source",
        [
            "All",
            "Remotive",
            "Arbeitnow"
        ]
    )

    limit = st.selectbox(
        "Maximum number of jobs",
        [5, 10, 20, 40],
        index=1
    )

    if st.button("Search Jobs", type="primary"):

        if role.strip():

            with st.spinner("Finding matching jobs..."):

                try:

                    jobs = search_jobs(
                        role,
                        limit,
                        source
                    )

                    st.session_state["found_jobs"] = jobs
                    st.session_state.pop("ranked_jobs", None)

                    st.success(
                        f"Found {len(jobs)} matching jobs!"
                    )

                    if not jobs:
                        st.info(
                            "No matching jobs found. Try another role or source."
                        )

                except RuntimeError as error:

                    st.error(str(error))

        else:

            st.warning("Please enter a job role.")

    jobs = st.session_state.get("found_jobs", [])

    if jobs:

        st.divider()

        st.subheader("Available Job Opportunities")

        for job in jobs:

            with st.container(border=True):

                st.subheader(job["title"])

                st.write("🏢 Company:", job["company"])
                st.write("📍 Location:", job["location"])
                st.write("💼 Job type:", job["job_type"])
                st.write("💰 Salary:", job["salary"])
                st.write("📅 Posted:", job["posted_date"])

                st.caption(
                    f"Source: {job['source']}"
                )

                with st.expander("View Job Description"):
                    st.write(job["description"])

                if job["url"]:

                    st.link_button(
                        "View Original Job & Apply",
                        job["url"]
                    )

                if st.button(
                    "⭐ Save Job",
                    key=f"save_{job.get('id') or job.get('url') or job['title']}"
                ):

                    try:

                        saved = add_application(job)

                        if saved:
                            st.success("Job saved successfully!")
                        else:
                            st.info("This job is already saved.")

                    except Exception as error:

                        st.error(
                            f"Unable to save job: {error}"
                        )


# --------------------------------------------------
# RESUME ANALYZER
# --------------------------------------------------

elif page == "Resume Analyzer":

    st.header("📄 Resume Analyzer")

    uploaded_file = st.file_uploader(
        "Upload your resume",
        type=["pdf"]
    )

    if uploaded_file:

        try:

            result = analyze_resume(uploaded_file)

            st.session_state["resume_analysis"] = result

            st.success("Resume analyzed successfully!")

            st.subheader("Resume Analysis Results")

            col1, col2 = st.columns(2)

            col1.metric(
                "Skills Identified",
                result["total_skills"]
            )

            col2.metric(
                "Resume Words",
                len(result["resume_text"].split())
            )

            st.subheader("Extracted Skills")

            if result["skills"]:
                st.write(", ".join(result["skills"]))
            else:
                st.warning("No matching skills found.")

            with st.expander("View Extracted Resume Text"):
                st.text(result["resume_text"])

        except Exception as error:

            st.error(
                f"Resume analysis failed: {error}"
            )


# --------------------------------------------------
# JOB MATCHING ENGINE
# --------------------------------------------------

elif page == "Job Matches":

    st.header("🎯 Resume–Job Matching")

    resume_data = st.session_state.get("resume_analysis")

    jobs = st.session_state.get("found_jobs", [])

    if not resume_data:

        st.warning(
            "Please upload your resume in Resume Analyzer first."
        )

    elif not jobs:

        st.warning(
            "Please search for jobs first."
        )

    else:

        st.write(
            "Compare your resume against available job descriptions."
        )

        st.caption(
            "The compatibility score is based on text similarity, "
            "not a prediction of hiring probability."
        )

        if st.button(
            "Analyze Job Matches",
            type="primary"
        ):

            with st.spinner("Analyzing your job matches..."):

                ranked_jobs = rank_jobs(
                    resume_data,
                    jobs
                )

                st.session_state["ranked_jobs"] = ranked_jobs

        ranked_jobs = st.session_state.get("ranked_jobs", [])

        if ranked_jobs:

            st.divider()

            st.subheader("Ranked Job Opportunities")

            for job in ranked_jobs:

                with st.container(border=True):

                    st.subheader(job["title"])

                    st.write("🏢 Company:", job["company"])
                    st.caption(f"Source: {job['source']}")

                    score = job["match_score"]

                    st.metric(
                        "Resume Compatibility",
                        f"{score}%"
                    )

                    st.progress(
                        min(max(score / 100, 0), 1)
                    )

                    st.write("✅ Matched Skills:")

                    if job["matched_skills"]:
                        st.write(", ".join(job["matched_skills"]))
                    else:
                        st.write("No matching skills identified.")

                    st.write("📚 Skills to Improve:")

                    if job["missing_skills"]:
                        st.write(", ".join(job["missing_skills"]))
                    else:
                        st.write("No missing skills identified.")

                    if job["url"]:

                        st.link_button(
                            "View Job & Apply",
                            job["url"]
                        )


# --------------------------------------------------
# APPLICATION TRACKER
# --------------------------------------------------

elif page == "Application Tracker":

    st.header("📊 Application Tracker")

    st.write(
        "Search, filter, manage and export your saved job opportunities."
    )

    applications = get_applications()

    if not applications:

        st.info(
            "No saved jobs yet. Visit Job Search and click ⭐ Save Job."
        )

    else:

        total = len(applications)

        applied = sum(
            1 for job in applications if job[6] == "Applied"
        )

        interviews = sum(
            1 for job in applications if job[6] == "Interview"
        )

        offers = sum(
            1 for job in applications if job[6] == "Offer"
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Saved", total)
        col2.metric("Applied", applied)
        col3.metric("Interviews", interviews)
        col4.metric("Offers", offers)

        st.divider()

        st.subheader("Find Your Applications")

        search_text = st.text_input(
            "Search by job title or company",
            placeholder="Example: Python or Google"
        )

        status_options = [
            "All",
            "Saved",
            "Ready to Apply",
            "Applied",
            "Interview",
            "Rejected",
            "Offer"
        ]

        selected_filter = st.selectbox(
            "Filter by application status",
            status_options
        )

        filtered_applications = []

        for job in applications:

            job_title = str(job[2] or "").lower()
            company = str(job[3] or "").lower()
            status = str(job[6] or "")

            matches_search = (
                search_text.lower() in job_title
                or search_text.lower() in company
            )

            matches_status = (
                selected_filter == "All"
                or selected_filter == status
            )

            if matches_search and matches_status:
                filtered_applications.append(job)

        st.write(
            f"Showing {len(filtered_applications)} of {total} saved jobs."
        )

        st.divider()

        export_data = []

        for job in applications:

            export_data.append({
                "Job Title": job[2],
                "Company": job[3],
                "Location": job[4],
                "Job URL": job[5],
                "Status": job[6],
                "Applied Date": job[7],
                "Notes": job[8],
                "Saved Date": job[9]
            })

        export_df = pd.DataFrame(export_data)

        csv_data = export_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="📥 Download All Applications as CSV",
            data=csv_data,
            file_name="jobpilot_applications.csv",
            mime="text/csv"
        )

        st.divider()

        st.subheader("Your Saved Jobs")

        available_statuses = [
            "Saved",
            "Ready to Apply",
            "Applied",
            "Interview",
            "Rejected",
            "Offer"
        ]

        if not filtered_applications:

            st.warning(
                "No applications match your search or filter."
            )

        for job in filtered_applications:

            job_id = job[0]
            title = job[2]
            company = job[3]
            location = job[4]
            job_url = job[5]
            current_status = job[6]
            saved_date = job[9]

            with st.container(border=True):

                st.subheader(title)

                st.write("🏢 Company:", company)
                st.write("📍 Location:", location)

                st.caption(
                    f"Saved on: {saved_date}"
                )

                col1, col2 = st.columns([2, 1])

                with col1:

                    selected_status = st.selectbox(
                        "Application Status",
                        available_statuses,
                        index=(
                            available_statuses.index(current_status)
                            if current_status in available_statuses
                            else 0
                        ),
                        key=f"status_{job_id}"
                    )

                with col2:

                    st.write("")

                    if st.button(
                        "🗑️ Delete Job",
                        key=f"delete_{job_id}"
                    ):

                        delete_application(job_id)
                        st.success("Job deleted successfully!")
                        st.rerun()

                if selected_status != current_status:

                    update_application_status(
                        job_id,
                        selected_status
                    )

                    st.success("Application status updated!")
                    st.rerun()

                if job_url:

                    st.link_button(
                        "View Job & Apply",
                        job_url
                    )

        st.divider()

        st.caption(
            "Your application data is stored locally in SQLite."
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "JobPilot AI | Built with Python, Streamlit and SQLite"
)
