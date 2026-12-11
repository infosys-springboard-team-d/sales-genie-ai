from __future__ import annotations

import os
import random

from locust import HttpUser, between, task
from locust.exception import StopUser


class SalesGenieUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self) -> None:
        email = os.getenv("LOCUST_USER_EMAIL", "").strip()
        password = os.getenv("LOCUST_USER_PASSWORD", "")
        if not email or not password:
            raise RuntimeError(
                "Set LOCUST_USER_EMAIL and LOCUST_USER_PASSWORD using "
                "scripts/run_load_test.sh."
            )

        with self.client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": password},
            name="POST /api/v1/auth/login",
            catch_response=True,
        ) as response:
            if response.status_code != 200:
                response.failure(f"Login failed with HTTP {response.status_code}")
                raise StopUser()
            try:
                token = response.json()["access_token"]
            except (KeyError, ValueError):
                response.failure("Login response did not contain an access token")
                raise StopUser() from None

        self.client.headers["Authorization"] = f"Bearer {token}"
        self.lead_ids: list[int] = []
        self._refresh_lead_ids()
        if not self.lead_ids:
            raise StopUser()

    def on_stop(self) -> None:
        if "Authorization" in self.client.headers:
            self.client.post(
                "/api/v1/auth/logout",
                name="POST /api/v1/auth/logout",
            )

    def _refresh_lead_ids(self) -> None:
        with self.client.get(
            "/api/v1/leads",
            params={"page": 1, "page_size": 100},
            name="GET /api/v1/leads",
            catch_response=True,
        ) as response:
            if response.status_code != 200:
                response.failure(f"Lead list failed with HTTP {response.status_code}")
                return
            try:
                items = response.json()["items"]
                self.lead_ids = [int(item["lead_id"]) for item in items]
            except (KeyError, TypeError, ValueError):
                response.failure("Lead list response did not match the API contract")
                return
            if not self.lead_ids:
                response.failure("No synthetic load-test leads were found")

    @task(5)
    def list_leads(self) -> None:
        self._refresh_lead_ids()

    @task(4)
    def get_lead(self) -> None:
        lead_id = random.choice(self.lead_ids)
        self.client.get(
            f"/api/v1/leads/{lead_id}",
            name="GET /api/v1/leads/{lead_id}",
        )

    @task(2)
    def get_analytics_summary(self) -> None:
        self.client.get(
            "/api/v1/analytics/summary",
            name="GET /api/v1/analytics/summary",
        )

    @task(1)
    def get_recommendations(self) -> None:
        self.client.get(
            "/api/v1/analytics/recommendations",
            name="GET /api/v1/analytics/recommendations",
        )

    @task(1)
    def health_check(self) -> None:
        self.client.get("/health", name="GET /health")
