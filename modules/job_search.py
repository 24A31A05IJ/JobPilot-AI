
import requests
from bs4 import BeautifulSoup

API_URL = "https://remotive.com/api/remote-jobs"


def search_jobs(role, limit=20):

    if not role or not role.strip():
        return []

    params = {
        "search": role.strip(),
        "limit": limit
    }

    headers = {
        "User-Agent": "JobPilotAI/1.0"
    }

    try:
        response = requests.get(
            API_URL,
            params=params,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        jobs = data.get("jobs", [])

        results = []

        for job in jobs:

            description = BeautifulSoup(
                job.get("description", ""),
                "html.parser"
            ).get_text(" ", strip=True)

            results.append({
                "id": job.get("id"),
                "title": job.get("title", "Not specified"),
                "company": job.get("company_name", "Not specified"),
                "location": job.get(
                    "candidate_required_location",
                    "Not specified"
                ),
                "job_type": job.get("job_type", "Not specified"),
                "salary": job.get("salary", "Not specified"),
                "description": description,
                "url": job.get("url"),
                "posted_date": job.get("publication_date"),
                "source": "Remotive"
            })

        return results

    except requests.RequestException as error:
        raise RuntimeError(f"Job search failed: {error}")

    except ValueError as error:
        raise RuntimeError(f"Invalid API response: {error}")
