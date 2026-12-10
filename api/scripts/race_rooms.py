"""Три одновременных запроса на одну аудиторию и один временной интервал."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import httpx

API_URL = "http://localhost:8000"
REQUESTS = 3


def create_event(number: int, barrier: Barrier) -> tuple[int, dict]:
    payload = {
        "title": f"Гонка за аудиторию №{number}",
        "description": "Проверка ограничения пересечения времени",
        "club_id": 1,
        "room_id": 3,
        "starts_at": "2027-12-15T18:00:00+07:00",
        "ends_at": "2027-12-15T20:00:00+07:00",
        "capacity": 20,
    }
    barrier.wait()
    response = httpx.post(f"{API_URL}/api/events", json=payload, timeout=30)
    return response.status_code, response.json() if response.content else {}


def main() -> None:
    barrier = Barrier(REQUESTS)
    with ThreadPoolExecutor(max_workers=REQUESTS) as executor:
        results = list(executor.map(lambda n: create_event(n, barrier), range(1, REQUESTS + 1)))

    created_ids = []
    for number, (status_code, body) in enumerate(results, start=1):
        detail = body.get("detail", body.get("title", "без тела ответа"))
        print(f"Запрос {number}: HTTP {status_code} — {detail}")
        if status_code == 201:
            created_ids.append(body["id"])

    for event_id in created_ids:
        response = httpx.delete(f"{API_URL}/api/events/{event_id}", timeout=10)
        print(f"Очистка мероприятия {event_id}: HTTP {response.status_code}")


if __name__ == "__main__":
    main()
