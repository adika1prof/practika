from locust import HttpUser
from locust import task
from locust import between


class ShopUser(HttpUser):

    host = "https://www.demoblaze.com"

    wait_time = between(1, 3)

    @task(3)
    def homepage(self):
        self.client.get("/")

    @task(2)
    def category(self):
        self.client.post(
            "/bycat",
            json={"cat": "phone"}
        )

    @task(1)
    def product(self):
        self.client.post(
            "/view",
            json={"id": "1"}
        )

    @task(1)
    def cart(self):
        self.client.post(
            "/viewcart",
            json={
                "cookie": "guest",
                "flag": True
            }
        )