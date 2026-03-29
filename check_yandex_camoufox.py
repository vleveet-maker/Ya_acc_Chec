"""Упрощённая проверка Yandex-аккаунтов через Camoufox (Playwright Firefox)."""

import logging
import inspect
from pathlib import Path
from time import sleep, time
from urllib.parse import urlparse

from camoufox import Camoufox
from openpyxl import load_workbook
from playwright.sync_api import TimeoutError as PlaywrightTimeout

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
    # Для socks5 Camoufox/Playwright корректнее отдавать строку с авторизацией внутри server
    cfg_geoip = {"geoip": True}
    if parsed.username or parsed.password:
        auth = ""
        if parsed.username:
            auth += parsed.username
        if parsed.password:
            auth += f":{parsed.password}"
        auth += "@"
        server = f"{parsed.scheme}://{auth}{parsed.hostname}"
        if parsed.port:
            server += f":{parsed.port}"
        return {"server": server, **cfg_geoip}
    cfg = {"server": server, **cfg_geoip}
    return cfg


def open_xlsx(path: Path):
    wb = load_workbook(path)
    ws = wb.active
    return wb, ws


def check_single_account(page, login: str, password: str) -> str:
    """Возвращает статус 'ok' или 'invalid'."""
    page.goto(URL_YA_AUTH, wait_until="domcontentloaded", timeout=60000)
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
    sleep(3)
    if page.locator('[id="field:input-login:hint"]').is_visible() or page.locator('[id="field:input-passwd:hint"]').is_visible():
        return "invalid"
    return "ok"


def check_yandex_accounts_camoufox_main(xlsx_path: str = "combined0.xlsx") -> None:
    logger.debug(f'Запуск функции {inspect.currentframe().f_code.co_name}')
    xlsx_file = Path(xlsx_path)
    if not xlsx_file.exists():
        logger.error(f"Файл {xlsx_file} не найден")
        return

    wb, ws = open_xlsx(xlsx_file)

    proxy_cfg = get_proxy_config()
    browser_wrapper = Camoufox(proxy=proxy_cfg) if proxy_cfg else Camoufox()
    fox = browser_wrapper.start()
    page = fox.new_page()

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
        logger.info(f"Проверка аккаунта {login}")
        status = check_single_account(page, login, password)
        status_col = LIST_WITH_COLUMNS_COMBINED.index("Status_yandex") + 1
        ws.cell(row=row, column=status_col, value=status)
        wb.save(xlsx_path)
        row += 1
        processed += 1
        if max_rows and processed >= max_rows:
            logger.info(f"Достигнут лимит проверок {max_rows}, останавливаемся.")
            break

    fox.close()
    wb.close()


if __name__ == '__main__':
    start_time = time()
    logging.basicConfig(
        handlers=[logging.StreamHandler()],
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    check_yandex_accounts_camoufox_main()
    print(f'Время ожидания составило {round((time() - start_time), 0)} сек')
    print('[!] Программа выполнена.')
