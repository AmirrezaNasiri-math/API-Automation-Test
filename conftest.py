import json

import allure
import pytest
import requests

from config import BASE_URL, AUTH_BASE_URL, TIMEOUT_BASE_URL, DATA_DIR, DEFAULT_TIMEOUT, FU_PATH, PLAN_ID, PLAN_VERSION
from helpers.api import send_request


def pytest_configure(config):
    if getattr(config.option, "numprocesses", None):
        raise pytest.UsageError("Run sequentially: simulator default-mode and last-request are shared state.")


@pytest.hookimpl(optionalhook=True)
def pytest_bdd_apply_tag(tag, function):
    # Gherkin uses Python-friendly underscores; the workbook uses hyphens.
    if tag.startswith("TC_S0_"):
        pytest.mark.case(tag.replace("_", "-"))(function)
        return True
    return None


def check_server(base_url):
    try:
        with requests.Session() as session:
            session.trust_env = False
            response = session.get(base_url + "/health", timeout=DEFAULT_TIMEOUT)
    except requests.exceptions.RequestException as error:
        pytest.fail(
            "Start the required simulator in VS Code first: " + base_url + "\n" + str(error),
            pytrace=False,
        )
    assert response.status_code == 200, "Simulator health check failed: " + base_url
    body = response.json()
    assert body["status"] == "UP"
    assert body["service"] == "fu-v3-simulator"
    assert body["path"] == FU_PATH
    return base_url


@pytest.fixture(scope="session")
def base_url():
    return check_server(BASE_URL)


@pytest.fixture(scope="session")
def auth_base_url():
    return check_server(AUTH_BASE_URL)


@pytest.fixture(scope="session")
def timeout_base_url():
    return check_server(TIMEOUT_BASE_URL)


@pytest.fixture
def api_session():
    session = requests.Session()
    session.trust_env = False
    session.headers.update({"Content-Type": "application/json"})

    yield session

    session.close()


@pytest.fixture
def reset_default_mode(api_session, base_url):
    response = send_request(
        api_session, "PUT", base_url + "/simulator/default-mode", payload={"mode": "S"},
    )
    assert response.status_code == 200

    yield

    response = send_request(
        api_session, "PUT", base_url + "/simulator/default-mode", payload={"mode": "S"},
    )
    assert response.status_code == 200


@pytest.fixture(scope="session")
def case_catalog():
    with (DATA_DIR / "case_catalog.json").open(encoding="utf-8") as file:
        return json.load(file)


@pytest.fixture(autouse=True)
def add_allure_details(request, case_catalog):
    marker = request.node.get_closest_marker("case")
    if marker is None:
        return

    case_id = marker.args[0]
    case = case_catalog[case_id]
    allure.dynamic.epic("Slice 0 - Standalone COM")
    allure.dynamic.feature(case["scenario_id"] + " - " + case["scenario_title_en"])
    allure.dynamic.story(case_id)
    allure.dynamic.title(case_id + " - " + case["title_en"])
    allure.dynamic.description(case["expected_en"])
    allure.dynamic.label("case_id", case_id)
    allure.dynamic.label("scenario_id", case["scenario_id"])
    allure.dynamic.label("expectation_basis", case["basis"])
    allure.dynamic.label("owner", "Amirreza Nasiri")
    allure.dynamic.label("plan", PLAN_ID + " v" + PLAN_VERSION)
    allure.dynamic.severity("critical" if case["priority"] == "High" else "normal")
