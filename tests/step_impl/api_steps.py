import uuid
import requests
from getgauge.python import step, data_store

# --- Конфигурация ---
BASE_URL = "http://127.0.0.1:8000"

# --- Вспомогательные функции ---


def api_request(method, endpoint, **kwargs):
    """Отправляет запрос к API и возвращает ответ."""
    url = f"{BASE_URL}{endpoint}"
    try:
        response = requests.request(method, url, **kwargs)
        response.raise_for_status()
        return response
    except requests.exceptions.HTTPError as err:
        return err.response

# --- Реализация шагов ---


@step("Очистить базу данных перед тестом")
def clear_database():
    api_request("POST", "/testing/clear-db")
    response = api_request("GET", "/tasks")
    assert response.status_code == 200
    assert len(response.json()) == 0, "База данных не была очищена"


@step("Создать новую задачу с названием <title> и описанием <description>")
def create_task(title, description):
    payload = {"title": title, "description": description}
    response = api_request("POST", "/tasks", json=payload)

    assert response.status_code == 201, f"Ожидался код 201, получен {response.status_code}"

    task_data = response.json()
    data_store.spec["created_task_id"] = task_data["id"]
    data_store.spec["created_task"] = task_data


@step("Проверить, что задача была создана успешно и ее статус <status>")
def verify_task_creation(status):
    task = data_store.spec["created_task"]
    assert task is not None, "Задача не была сохранена в data_store"
    assert task["id"] is not None, "У созданной задачи нет ID"
    assert task["status"] == status, f"Ожидался статус '{status}', но получен '{task['status']}'"


@step("Получить список всех задач и убедиться, что в нем есть <title>")
def get_all_tasks_and_verify(title):
    response = api_request("GET", "/tasks")
    assert response.status_code == 200

    tasks = response.json()
    assert any(
        task["title"] == title for task in tasks), f"Задача с названием '{title}' не найдена в списке"


@step("Получить созданную задачу по ID и проверить ее данные")
def get_task_by_id_and_verify():
    task_id = data_store.spec["created_task_id"]
    original_task = data_store.spec["created_task"]

    response = api_request("GET", f"/tasks/{task_id}")
    assert response.status_code == 200

    fetched_task = response.json()
    assert fetched_task["id"] == original_task["id"]
    assert fetched_task["title"] == original_task["title"]
    assert fetched_task["description"] == original_task["description"]


@step("Обновить задачу, изменив ее статус на <new_status>")
def update_task_status(new_status):
    task_id = data_store.spec["created_task_id"]
    payload = {"status": new_status}
    response = api_request("PUT", f"/tasks/{task_id}", json=payload)

    assert response.status_code == 200
    data_store.spec["updated_task"] = response.json()


@step("Проверить, что статус задачи изменился на <expected_status>")
def verify_task_status_update(expected_status):
    updated_task = data_store.spec["updated_task"]
    assert updated_task["status"] == expected_status, f"Ожидался статус '{expected_status}', получен '{updated_task['status']}'"

    task_id = data_store.spec["created_task_id"]
    response = api_request("GET", f"/tasks/{task_id}")
    assert response.json()["status"] == expected_status


@step("Удалить созданную задачу")
def delete_created_task():
    task_id = data_store.spec["created_task_id"]
    response = api_request("DELETE", f"/tasks/{task_id}")
    assert response.status_code == 204, "Ожидался код 204 после удаления"


@step("Убедиться, что задача была удалена")
def verify_task_deletion():
    task_id = data_store.spec["created_task_id"]
    response = api_request("GET", f"/tasks/{task_id}")
    assert response.status_code == 404, "Задача все еще доступна после удаления, ожидался код 404"

# --- Шаги для негативных сценариев ---


@step("Попытаться получить задачу по случайному ID и ожидать ошибку <status_code> Not Found")
def get_non_existent_task(status_code):
    random_id = uuid.uuid4()
    response = api_request("GET", f"/tasks/{random_id}")
    assert response.status_code == int(
        status_code), f"Ожидался код {status_code}, получен {response.status_code}"


@step("Попытаться обновить задачу по случайному ID и ожидать ошибку <status_code> Not Found")
def update_non_existent_task(status_code):
    random_id = uuid.uuid4()
    payload = {"title": "Новое название"}
    response = api_request("PUT", f"/tasks/{random_id}", json=payload)
    assert response.status_code == int(
        status_code), f"Ожидался код {status_code}, получен {response.status_code}"


@step("Попытаться удалить задачу по случайному ID и ожидать ошибку <status_code> Not Found")
def delete_non_existent_task(status_code):
    random_id = uuid.uuid4()
    response = api_request("DELETE", f"/tasks/{random_id}")
    assert response.status_code == int(
        status_code), f"Ожидался код {status_code}, получен {response.status_code}"
