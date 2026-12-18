"""Pruebas E2E automatizadas de interfaz web con Selenium WebDriver (Chrome).

Ejercitan de punta a punta los dos modos de entrada sobre la interfaz real:
1) Modo 1 radiografia (DICOM frontal PA -> X2CT-GAN -> visor radiograph_viewer.html).
2) Modo 4 proyecciones (.npy 0/45/90/135 -> EN-1 + EN-2 + MarchingCubes -> visor 3D y borrado).

Variables de entorno opcionales:
- E2E_BASE_URL: URL base del sistema (por defecto https://radvol3d.me).
- E2E_HEADLESS: "1" para ejecutar sin ventana visible; "0" (defecto) abre Chrome visible.
- E2E_DICOM_PATH: ruta a una radiografia .dcm valida para el modo 1 vista.
- E2E_PROJECTIONS_DIR: carpeta con las 4 proyecciones *_000/_045/_090/_135.npy.
"""

from __future__ import annotations

import os
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

import pytest

selenium = pytest.importorskip("selenium", reason="Selenium no esta instalado en este entorno.")
from selenium import webdriver  # noqa: E402
from selenium.common.exceptions import TimeoutException  # noqa: E402
from selenium.webdriver.chrome.options import Options  # noqa: E402
from selenium.webdriver.common.by import By  # noqa: E402
from selenium.webdriver.support import expected_conditions as ec  # noqa: E402
from selenium.webdriver.support.ui import WebDriverWait  # noqa: E402

pytestmark = pytest.mark.e2e

BASE_URL = os.environ.get("E2E_BASE_URL", "https://radvol3d.me").rstrip("/")
HEADLESS = os.environ.get("E2E_HEADLESS", "0") == "1"
STEP_PAUSE = float(os.environ.get("E2E_STEP_PAUSE", "1.5"))
TYPE_DELAY = float(os.environ.get("E2E_TYPE_DELAY", "0.06"))
VIEWER_HOLD_SEC = float(os.environ.get("E2E_VIEWER_HOLD_SEC", "15.0"))
SCREENSHOT_DIR = Path(__file__).resolve().parent / "reports" / "selenium_screenshots"

DEFAULT_DICOM_CANDIDATES = [
    Path(os.environ.get("E2E_DICOM_PATH", "")) if os.environ.get("E2E_DICOM_PATH") else Path("__none__"),
    Path(r"C:\Users\LENOVO\Downloads\TALLER-1-feature-layer2-processing\ejemplos_descargados_1vista\torax_pa_real_test1.dcm"),
]

DEFAULT_PROJ_DIR_CANDIDATES = [
    Path(os.environ.get("E2E_PROJECTIONS_DIR", "")) if os.environ.get("E2E_PROJECTIONS_DIR") else Path("__none__"),
    Path(r"C:\Users\LENOVO\Downloads\lung_003_128_four_angles"),
    Path(r"C:\Users\LENOVO\Downloads\CASOS_DE_PRUEBA_SISTEMA\CASO_3_PULMON_4_PROYECCIONES_NPY"),
]


def _check_server_reachable() -> None:
    try:
        with urllib.request.urlopen(f"{BASE_URL}/health", timeout=10) as resp:
            if resp.status != 200:
                pytest.skip(f"{BASE_URL}/health devolvio {resp.status}")
    except Exception as exc:
        pytest.skip(f"No se pudo conectar a {BASE_URL}/health: {exc}")


def _delete_study_api(study_code: str) -> None:
    req = urllib.request.Request(f"{BASE_URL}/studies/{study_code}", method="DELETE")
    try:
        with urllib.request.urlopen(req, timeout=20):
            pass
    except urllib.error.HTTPError:
        pass
    except Exception:
        pass


def _find_dicom_file() -> Path:
    for candidate in DEFAULT_DICOM_CANDIDATES:
        if candidate.is_file():
            return candidate
    pytest.skip("No se encontro un archivo DICOM de prueba (.dcm). Define E2E_DICOM_PATH.")


def _find_four_projections() -> list[Path]:
    for folder in DEFAULT_PROJ_DIR_CANDIDATES:
        if folder.is_dir():
            files = [
                next(folder.glob("*000.npy"), None),
                next(folder.glob("*045.npy"), None),
                next(folder.glob("*090.npy"), None),
                next(folder.glob("*135.npy"), None),
            ]
            if all(f is not None and f.is_file() for f in files):
                return [f for f in files if f is not None]
    pytest.skip("No se encontraron las 4 proyecciones .npy (000/045/090/135). Define E2E_PROJECTIONS_DIR.")


def _save_shot(driver: webdriver.Chrome, name: str) -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    driver.save_screenshot(str(SCREENSHOT_DIR / f"{name}.png"))


def _pause(seconds: float | None = None) -> None:
    if not HEADLESS:
        time.sleep(STEP_PAUSE if seconds is None else seconds)


def _type_slow(element, text: str) -> None:
    element.clear()
    if HEADLESS or TYPE_DELAY <= 0:
        element.send_keys(text)
        return
    for ch in text:
        element.send_keys(ch)
        time.sleep(TYPE_DELAY)


def _login_and_open_new_study(driver: webdriver.Chrome, wait: WebDriverWait) -> None:
    driver.get(f"{BASE_URL}/static/")
    _pause(1.8)

    # Si aparece la vista de acceso medico, inicia sesion escribiendo paso a paso.
    login_view = driver.find_elements(By.ID, "v-login")
    if login_view and "on" in (login_view[0].get_attribute("class") or ""):
        _type_slow(driver.find_element(By.ID, "login-identifier"), "qa.selenium@upao.edu.pe")
        _pause(0.6)
        _type_slow(driver.find_element(By.ID, "login-password"), "RadVol3D-E2E")
        _pause(1.0)
        driver.find_element(By.CSS_SELECTOR, "#login-form button[type='submit']").click()
        _pause(2.0)

    nav_new = wait.until(ec.element_to_be_clickable((By.CSS_SELECTOR, '#nav button[data-go="new"]')))
    nav_new.click()
    wait.until(ec.visibility_of_element_located((By.ID, "f-code")))
    _pause(1.2)


def _fill_study_form(driver: webdriver.Chrome, study_code: str, mode: str) -> None:
    _type_slow(driver.find_element(By.ID, "f-code"), study_code)
    _pause(0.5)
    _type_slow(driver.find_element(By.ID, "f-patient-name"), "Prueba")
    _pause(0.4)
    _type_slow(driver.find_element(By.ID, "f-patient-surname"), "Selenium")
    _pause(0.4)
    _type_slow(driver.find_element(By.ID, "f-patient-dni"), "12345678")
    _pause(0.8)

    mode_btn = driver.find_element(By.CSS_SELECTOR, f'#mode-pick button[data-mode="{mode}"]')
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", mode_btn)
    _pause(0.6)
    mode_btn.click()
    _pause(1.2)

    create_btn = driver.find_element(By.ID, "btn-create")
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", create_btn)
    _pause(0.6)
    create_btn.click()


@pytest.fixture
def browser():
    _check_server_reachable()
    options = Options()
    if HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,960")
    options.add_argument("--disable-gpu-sandbox")
    options.add_argument("--ignore-certificate-errors")
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(60)
    try:
        yield driver
    finally:
        driver.quit()


def test_selenium_e2e_single_radiograph_mode(browser: webdriver.Chrome) -> None:
    """CP-E2E-SEL-01: Flujo completo en navegador para Modo 1 Radiografia (DICOM real)."""
    dicom_path = _find_dicom_file()
    study_code = f"it_sel_rx_{uuid.uuid4().hex[:8]}"
    wait = WebDriverWait(browser, 30)

    try:
        _login_and_open_new_study(browser, wait)
        _fill_study_form(browser, study_code, mode="radiograph")

        wait.until(lambda d: "hidden" not in (d.find_element(By.ID, "study-created").get_attribute("class") or ""))
        _pause(1.2)
        _save_shot(browser, "01_rx_estudio_creado")

        file_input = browser.find_element(By.ID, "file-rx")
        file_input.send_keys(str(dicom_path.resolve()))
        _pause(1.5)

        upload_btn = wait.until(ec.element_to_be_clickable((By.ID, "btn-upload")))
        browser.execute_script("arguments[0].scrollIntoView({block: 'center'});", upload_btn)
        _pause(0.8)
        upload_btn.click()

        process_btn = wait.until(ec.element_to_be_clickable((By.ID, "btn-process")))
        _pause(1.2)
        _save_shot(browser, "02_rx_dicom_subido")
        process_btn.click()

        # Esperar pantalla de procesamiento y finalizacion del pipeline X2CT-GAN
        wait.until(lambda d: "on" in (d.find_element(By.ID, "v-run").get_attribute("class") or ""))
        _pause(1.5)
        _save_shot(browser, "03_rx_procesando")

        long_wait = WebDriverWait(browser, 180, poll_frequency=2.0)
        open_btn = long_wait.until(ec.element_to_be_clickable((By.ID, "btn-open")))
        _pause(1.5)
        _save_shot(browser, "04_rx_completado")
        open_btn.click()

        # Redireccion al visor especifico de 1 radiografia y espera completa de renderizado
        wait.until(lambda d: "radiograph_viewer.html" in d.current_url)
        wait.until(ec.visibility_of_element_located((By.TAG_NAME, "canvas")))
        _pause(VIEWER_HOLD_SEC)
        _save_shot(browser, "05_rx_visor_3d")
    finally:
        _delete_study_api(study_code)


def test_selenium_e2e_four_projections_mode(browser: webdriver.Chrome) -> None:
    """CP-E2E-SEL-02: Flujo completo en navegador para Modo 4 Proyecciones (.npy -> EN-1/EN-2 -> Visor 3D -> Borrado)."""
    proj_files = _find_four_projections()
    study_code = f"it_sel_4v_{uuid.uuid4().hex[:8]}"
    wait = WebDriverWait(browser, 30)

    try:
        _login_and_open_new_study(browser, wait)
        _fill_study_form(browser, study_code, mode="projections")

        wait.until(lambda d: "hidden" not in (d.find_element(By.ID, "study-created").get_attribute("class") or ""))
        _pause(1.2)
        _save_shot(browser, "06_4v_estudio_creado")

        file_many = browser.find_element(By.ID, "file-many")
        file_many.send_keys("\n".join(str(p.resolve()) for p in proj_files))
        _pause(1.8)

        upload_btn = wait.until(ec.element_to_be_clickable((By.ID, "btn-upload")))
        browser.execute_script("arguments[0].scrollIntoView({block: 'center'});", upload_btn)
        _pause(0.8)
        upload_btn.click()

        process_btn = wait.until(ec.element_to_be_clickable((By.ID, "btn-process")))
        _pause(1.5)
        _save_shot(browser, "07_4v_proyecciones_subidas")
        process_btn.click()

        wait.until(lambda d: "on" in (d.find_element(By.ID, "v-run").get_attribute("class") or ""))
        _pause(1.5)
        _save_shot(browser, "08_4v_procesando")

        # En VPS CPU, el pipeline de 4 vistas (EN-1 + EN-2 + mallas) toma ~2-3 min.
        long_wait = WebDriverWait(browser, 360, poll_frequency=3.0)
        open_btn = long_wait.until(ec.element_to_be_clickable((By.ID, "btn-open")))
        _pause(1.5)
        _save_shot(browser, "09_4v_completado")
        open_btn.click()

        wait.until(lambda d: "on" in (d.find_element(By.ID, "v-viewer").get_attribute("class") or ""))
        wait.until(ec.visibility_of_element_located((By.ID, "cv3d")))
        # Esperar a que carguen las lesiones y las mallas 3D (que desaparezca el aviso de carga #vw-msg).
        WebDriverWait(browser, 60).until(
            lambda d: "Cargando" not in (d.find_element(By.ID, "f-title").text or "")
        )
        WebDriverWait(browser, 60).until(
            lambda d: "Cargando" not in (d.find_element(By.ID, "vw-msg").text or "")
        )
        assert study_code in browser.find_element(By.ID, "ov-case").text
        _pause(VIEWER_HOLD_SEC)
        _save_shot(browser, "10_4v_visor_3d")

        # Eliminar el estudio desde el propio boton de la interfaz y confirmar alerta
        delete_btn = wait.until(ec.element_to_be_clickable((By.ID, "btn-delete")))
        browser.execute_script("arguments[0].scrollIntoView({block: 'center'});", delete_btn)
        _pause(1.0)
        delete_btn.click()
        try:
            alert = WebDriverWait(browser, 10).until(ec.alert_is_present())
            _pause(1.2)
            alert.accept()
        except TimeoutException:
            pass

        wait.until(lambda d: "on" in (d.find_element(By.ID, "v-history").get_attribute("class") or ""))
        _pause(2.5)
        _save_shot(browser, "11_4v_eliminado_historial")
    finally:
        _delete_study_api(study_code)
