"""Упрощённая проверка Yandex-аккаунтов через Playwright + BrowserForge (Chromium)."""

import logging
import inspect
from pathlib import Path
from time import sleep, time
from urllib.parse import urlparse
from os import makedirs

from browserforge.fingerprints import FingerprintGenerator
from browserforge.injectors.playwright import NewContext
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

from openpyxl import load_workbook

from config import LIST_WITH_COLUMNS_COMBINED
from txt_utils import read_parameters_from_txt_file_and_add_to_dict

logger = logging.getLogger(__name__)

PARAM_DICT = read_parameters_from_txt_file_and_add_to_dict()

URL_YA_AUTH = 'https://passport.yandex.ru/auth/add/login'


def get_proxy_config():
    if PARAM_DICT.get("USE_PROXY", "False") != "True":
        return None
    proxy_url = PARAM_DICT.get("PROXY_URL")
    if not proxy_url:
        return None
    parsed = urlparse(proxy_url)
    server = f"{parsed.scheme}://{parsed.hostname}"
    if parsed.port:
        server += f":{parsed.port}"
    cfg = {"server": server}
    if parsed.username:
        cfg["username"] = parsed.username
    if parsed.password:
        cfg["password"] = parsed.password
    return cfg


def open_xlsx(path: Path):
    wb = load_workbook(path)
    ws = wb.active
    return wb, ws


def check_single_account(page, login: str, password: str) -> str:
    """Возвращает статус 'ok' или 'invalid'."""
    page.goto(URL_YA_AUTH, wait_until="domcontentloaded", timeout=60000)
    sleep(2)
    try:
        login_field = page.locator("#passp-field-login")
        login_field.fill(login, timeout=10000)
        login_field.press("Enter")
    except PlaywrightTimeout:
        logger.error("Поле логина не найдено")
        return "invalid"
    sleep(1)
    try:
        pass_field = page.locator("#passp-field-passwd")
        pass_field.fill(password, timeout=10000)
        pass_field.press("Enter")
    except PlaywrightTimeout:
        logger.error("Поле пароля не найдено")
        return "invalid"
    # ждём либо ошибку, либо переход дальше
    sleep(3)
    if page.locator('[id="field:input-login:hint"]').is_visible() or page.locator('[id="field:input-passwd:hint"]').is_visible():
        return "invalid"
    return "ok"


def enter_secret_if_present(page, secret: str):
    """Если появилась форма с секретным вопросом, вводим secret и жмём Enter."""
    if not secret:
        return
    # Попытки найти поле ввода (секретный вопрос/код)
    selectors = [
        'input[type="text"]',
        'input[type="password"]',
        '[data-t="field:input-question"]',
        '[name="answer"]',
    ]
    for sel in selectors:
        try:
            loc = page.locator(sel).first
            if loc.is_visible(timeout=2000):
                loc.fill(str(secret))
                loc.press("Enter")
                page.wait_for_load_state("networkidle", timeout=20000)
                return
        except Exception:
            continue


def click_not_now_if_present(page):
    """Нажать кнопку 'Не сейчас' если она есть, и подождать загрузки."""
    selectors = [
        "text=Не сейчас",
        "button:has-text(\"Не сейчас\")",
    ]
    for sel in selectors:
        try:
            btn = page.locator(sel).first
            if btn.is_visible(timeout=2000):
                btn.click()
                page.wait_for_load_state("networkidle", timeout=20000)
                sleep(3)
                return
        except Exception:
            continue


def check_single_account_with_retry(page, login: str, password: str) -> str:
    """Пробует один раз, при неудаче делает back и повторяет."""
    status = check_single_account(page, login, password)
    if status == "ok":
        return status
    if status != "invalid":
        return status
    # retry
    sleep(2)
    try:
        page.go_back(wait_until="domcontentloaded", timeout=30000)
    except Exception as exc:
        logger.warning(f'Не удалось вернуться назад: {exc}')
    sleep(2)
    return check_single_account(page, login, password)


def check_yandex_accounts_browserforge_main(xlsx_path: str = "combined0.xlsx") -> None:
    logger.debug(f'Запуск функции {inspect.currentframe().f_code.co_name}')
    xlsx_file = Path(xlsx_path)
    if not xlsx_file.exists():
        logger.error(f"Файл {xlsx_file} не найден")
        return

    wb, ws = open_xlsx(xlsx_file)

    with sync_playwright() as p:
        proxy_cfg = get_proxy_config()
        browser = p.chromium.launch(
            headless=PARAM_DICT.get('HEADLESS', 'False') == 'True',
            args=["--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=0"],
            proxy=proxy_cfg,
        )
        fp = FingerprintGenerator().generate()
        context = NewContext(browser, fingerprint=fp)
        page = context.new_page()

        row = 2
        max_rows = PARAM_DICT.get("MAX_ROWS_TO_CHECK")
        max_rows = int(max_rows) if max_rows and max_rows.isdigit() else None
        processed = 0
        while True:
            login_cell = ws.cell(row=row, column=1)
            if login_cell.value is None:
                break
            login = str(login_cell.value)
            password = str(ws.cell(row=row, column=2).value or "")
            secret = str(ws.cell(row=row, column=3).value or "")
            # Если уже инвалид, пропускаем (не используем)
            status_col = LIST_WITH_COLUMNS_COMBINED.index("Status_yandex") + 1 if "Status_yandex" in LIST_WITH_COLUMNS_COMBINED else 4
            if ws.cell(row=row, column=status_col).value == "invalid":
                logger.info(f"Аккаунт {login} уже invalid, пропуск.")
                row += 1
                continue

            logger.info(f"Проверка аккаунта {login}")
            status = check_single_account_with_retry(page, login, password)
            ws.cell(row=row, column=status_col, value=status)

            # Сохраняем состояние браузера (cookies/localStorage) если успех
            if status == "ok" and PARAM_DICT.get("SAVE_STATE_ON_OK", "False") == "True":
                enter_secret_if_present(page, secret)
                click_not_now_if_present(page)
                states_dir = Path("system_files/browserforge_states")
                states_dir.mkdir(parents=True, exist_ok=True)
                state_path = states_dir / f"{login.replace('@', '_')}.json"
                context.storage_state(path=str(state_path))
                logger.info(f"Состояние браузера сохранено в {state_path}")

            wb.save(xlsx_path)
            row += 1
            processed += 1
            if max_rows and processed >= max_rows:
                logger.info(f"Достигнут лимит проверок {max_rows}, останавливаемся.")
                break

        browser.close()
    wb.close()


if __name__ == '__main__':
    start_time = time()
    logging.basicConfig(
        handlers=[logging.StreamHandler()],
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    check_yandex_accounts_browserforge_main()
    print(f'Время ожидания составило {round((time() - start_time), 0)} сек')
    print('[!] Программа выполнена.')
