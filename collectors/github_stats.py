"""
GitHub statistics collector using the REST API.

Tracks repository metrics (stars, forks, issues, PRs) for top open-source
projects, mapped to Engineering benchmarks.
"""

import time
from collectors.base import BaseCollector
from config.settings import GITHUB_TOKEN, GITHUB_REPOS_TO_TRACK


class GitHubCollector(BaseCollector):
    SOURCE_NAME = "GitHub"
    SOURCE_TYPE = "api"
    SOURCE_URL = "https://api.github.com"
    SOURCE_DESCRIPTION = "GitHub repository statistics for engineering benchmarks"
    REFRESH_SCHEDULE = "daily"

    def __init__(self):
        super().__init__()
        self.headers = {"Accept": "application/vnd.github.v3+json"}
        if GITHUB_TOKEN:
            self.headers["Authorization"] = f"token {GITHUB_TOKEN}"
            self.logger.info("GitHub: using authenticated requests (5000 req/hr)")
        else:
            self.logger.warning("GitHub: unauthenticated (60 req/hr). Set GITHUB_TOKEN for more.")

    def collect(self) -> list[dict]:
        records = []
        current_year = time.localtime().tm_year

        for repo_full_name in GITHUB_REPOS_TO_TRACK:
            try:
                self.logger.info(f"Fetching GitHub repo: {repo_full_name}")
                repo_data = self._fetch_repo_stats(repo_full_name, current_year)
                records.extend(repo_data)

                # Rate limiting: 1 second between repos
                time.sleep(1)

            except Exception as e:
                self.logger.error(f"Error fetching {repo_full_name}: {e}")
                continue

        self.logger.info(f"GitHub: collected {len(records)} total records")
        return records

    def _fetch_repo_stats(self, repo_full_name: str, year: int) -> list[dict]:
        """Fetch key metrics for a single repository."""
        records = []
        url = f"https://api.github.com/repos/{repo_full_name}"

        try:
            resp = self._fetch_url(url, headers=self.headers)
            data = resp.json()

            org_name = repo_full_name.split("/")[0]
            repo_name = repo_full_name.split("/")[1]

            # Stars — proxy for community impact / quality
            records.append({
                "kpi_name": "GitHub Stars",
                "kpi_value": data.get("stargazers_count", 0),
                "unit": "count",
                "department": "Engineering",
                "pillar": "Quality",
                "industry": "Technology",
                "region": "Global",
                "country_code": None,
                "year": year,
                "quarter": None,
                "description": f"Star count for {repo_full_name}",
                "is_higher_better": True,
                "company_size": "Enterprise (1000+)",
            })

            # Open Issues — proxy for maintenance workload
            records.append({
                "kpi_name": "Open Issues",
                "kpi_value": data.get("open_issues_count", 0),
                "unit": "count",
                "department": "Engineering",
                "pillar": "Speed",
                "industry": "Technology",
                "region": "Global",
                "country_code": None,
                "year": year,
                "quarter": None,
                "description": f"Open issues for {repo_full_name}",
                "is_higher_better": False,
                "company_size": "Enterprise (1000+)",
            })

            # Forks — proxy for collaboration
            records.append({
                "kpi_name": "GitHub Forks",
                "kpi_value": data.get("forks_count", 0),
                "unit": "count",
                "department": "Engineering",
                "pillar": "Collaboration",
                "industry": "Technology",
                "region": "Global",
                "country_code": None,
                "year": year,
                "quarter": None,
                "description": f"Fork count for {repo_full_name}",
                "is_higher_better": True,
                "company_size": "Enterprise (1000+)",
            })

            # Repo Size — proxy for codebase complexity
            records.append({
                "kpi_name": "Repository Size (KB)",
                "kpi_value": data.get("size", 0),
                "unit": "KB",
                "department": "Engineering",
                "pillar": "Efficiency",
                "industry": "Technology",
                "region": "Global",
                "country_code": None,
                "year": year,
                "quarter": None,
                "description": f"Repo size for {repo_full_name}",
                "is_higher_better": False,
                "company_size": "Enterprise (1000+)",
            })

            # Watchers — proxy for engagement
            records.append({
                "kpi_name": "GitHub Watchers",
                "kpi_value": data.get("subscribers_count", data.get("watchers_count", 0)),
                "unit": "count",
                "department": "Engineering",
                "pillar": "Collaboration",
                "industry": "Technology",
                "region": "Global",
                "country_code": None,
                "year": year,
                "quarter": None,
                "description": f"Watcher count for {repo_full_name}",
                "is_higher_better": True,
                "company_size": "Enterprise (1000+)",
            })

        except Exception as e:
            self.logger.error(f"Error processing {repo_full_name}: {e}")

        return records
