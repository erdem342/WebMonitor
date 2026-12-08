from locust import HttpUser, task, between


class WebMonitorUser(HttpUser):
    wait_time = between(1, 3)

    @task(5)
    def get_sites(self):
        self.client.get("/sites", name="/sites")

    @task(3)
    def get_global_statistics(self):
        self.client.get("/statistics", name="/statistics")

    @task(2)
    def get_site_statistics(self):
        response = self.client.get("/sites", name="/sites")

        if response.status_code == 200:
            sites = response.json()

            if sites:
                site_id = sites[0]["id"]
                self.client.get(
                    f"/sites/{site_id}/statistics",
                    name="/sites/[id]/statistics"
                )
