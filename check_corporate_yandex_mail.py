"""Corporate Yandex mailbox audit with proxy support from proxy.txt.

Flow:
1. Read accounts from Excel (default: combined.xlsx).
2. Try to sign in to Yandex Mail with login/password.
3. If secret answer is requested, enter value from column 3.
4. Save status and cookies/state for accessible accounts.
5. Delete rows for invalid/deleted accounts.
"""

from __future__ import annotations

import inspect
import json
import logging
import re
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from time import sleep, time
from urllib.parse import urlparse

from browserforge.fingerprints import FingerprintGenerator
from browserforge.injectors.playwright import NewContext
from openpyxl import load_workbook
from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

from txt_utils import read_parameters_from_txt_file_and_add_to_dict

logger = logging.getLogger(__name__)

PARAM_DICT = read_parameters_from_txt_file_and_add_to_dict()

URL_YA_AUTH = "https://passport.yandex.ru/auth/add/login"
URL_YA_MAIL = "https://mail.yandex.ru/"

DEFAULT_XLSX_FILE = "combined.xlsx"
DEFAULT_PROXY_FILE = "proxy.txt"

DELETE_STATUSES = {"invalid", "not exist"}
SAVE_STATE_STATUSES = {"ok", "sms", "recovery", "yandex_id"}


@dataclass
class ProxyConfig:
    server: str
    username: str | None = None
    password: str | None = None

    def as_playwright_proxy(self) -> dict:
        cfg = {"server": self.server}
        if self.username:
            cfg["username"] = self.username
        if self.password:
            cfg["password"] = self.password
        return cfg


def parse_proxy_line(line: str) -> ProxyConfig | None:
    raw = line.strip()
    if not raw:
        return None

    # Full URL format, e.g. http://user:pass@host:port
    if "://" in raw:
        parsed = urlparse(raw)
        if not parsed.hostname or not parsed.port:
            return None
        return ProxyConfig(
            server=f"{parsed.scheme}://{parsed.hostname}:{parsed.port}",
            username=parsed.username,
            password=parsed.password,
        )

    # host:port@login:pass
    host_first = re.match(r"^(?P<host>[^:@]+):(?P<port>\d+)@(?P<user>[^:@]+):(?P<pwd>.+)$", raw)
    if host_first:
        return ProxyConfig(
            server=f"http://{host_first.group('host')}:{host_first.group('port')}",
            username=host_first.group("user"),
            password=host_first.group("pwd"),
        )

    # user:pass@host:port
    auth_first = re.match(r"^(?P<user>[^:@]+):(?P<pwd>[^:@]+)@(?P<host>[^:@]+):(?P<port>\d+)$", raw)
    if auth_first:
        return ProxyConfig(
            server=f"http://{auth_first.group('host')}:{auth_first.group('port')}",
            username=auth_first.group("user"),
            password=auth_first.group("pwd"),
        )

    # host:port
    host_port = re.match(r"^(?P<host>[^:@]+):(?P<port>\d+)$", raw)
    if host_port:
        return ProxyConfig(server=f"http://{host_port.group('host')}:{host_port.group('port')}")

    return None


def load_proxy_from_file(proxy_file: Path) -> ProxyConfig | None:
    if not proxy_file.exists():
        logger.warning("Proxy file %s not found. Running without proxy.", proxy_file)
        return None

    for line in proxy_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        cfg = parse_proxy_line(line)
        if cfg:
            return cfg

    logger.warning("No valid proxy line found in %s. Running without proxy.", proxy_file)
    return None


def verify_proxy(playwright, proxy_dict: dict | None) -> bool:
    if not proxy_dict:
        return True

    request_context = None
    try:
        request_context = playwright.request.new_context(proxy=proxy_dict)
        response = request_context.get("https://api.ipify.org", timeout=15000)
        if not response.ok:
            logger.error("Proxy preflight failed: HTTP %s", response.status)
            return False
        body = response.text().strip()
        logger.info("Proxy preflight ok, external IP: %s", body)
        return True
    except Exception as exc:
        logger.error("Proxy preflight failed: %s", exc)
        return False
    finally:
        if request_context:
            try:
                request_context.dispose()
            except Exception:
                pass


def has_header_row(ws) -> bool:
    value = ws.cell(row=1, column=1).value
    if value is None:
        return False
    return str(value).strip().lower() in {"login", "email", "почта"}


def get_visible_hint_text(page) -> str | None:
    for selector in ('[id="field:input-login:hint"]', '[id="field:input-passwd:hint"]'):
        try:
            loc = page.locator(selector).first
            if loc.is_visible(timeout=1500):
                text = loc.inner_text(timeout=1500).strip()
                if text:
                    return text
        except Exception:
            continue
    return None


def map_hint_to_status(hint_text: str) -> str:
    text = hint_text.lower()
    if "не подойдет" in text or "не существует" in text or "не удалось найти аккаунт" in text:
        return "not exist"
    if "неверн" in text or "неправильн" in text:
        return "invalid"
    return "invalid"


def ensure_login_field(page) -> bool:
    for _ in range(2):
        try:
            if page.locator("#passp-field-login").first.is_visible(timeout=3000):
                return True
        except Exception:
            pass
        try:
            page.go_back(wait_until="domcontentloaded", timeout=15000)
            sleep(2)
        except Exception:
            pass
    return False


def enter_secret_answer_if_present(page, answer: str) -> str | None:
    selectors = ["#passp-field-question", '[name="answer"]', 'input[data-t*="question"]']
    for selector in selectors:
        try:
            field = page.locator(selector).first
            if field.is_visible(timeout=1500):
                if answer:
                    field.fill(str(answer), timeout=3000)
                    field.press("Enter")
                    sleep(2)
                    return None
                return "recovery"
        except Exception:
            continue
    return None


def click_not_now_if_present(page) -> None:
    selectors = [
        "button:has-text('Не сейчас')",
        "text=Не сейчас",
    ]
    for selector in selectors:
        try:
            btn = page.locator(selector).first
            if btn.is_visible(timeout=1200):
                btn.click()
                sleep(1)
                return
        except Exception:
            continue


def detect_post_login_status(page) -> str:
    # Phone/SMS challenge.
    try:
        if page.locator("#passp-field-phoneCode").first.is_visible(timeout=1200):
            return "sms"
    except Exception:
        pass

    hint_text = get_visible_hint_text(page)
    if hint_text:
        return map_hint_to_status(hint_text)

    # If still on passport/id pages without explicit error, treat as extra verification required.
    url = page.url.lower()
    if "passport.yandex" in url or "id.yandex" in url:
        return "yandex_id"

    if "mail.yandex" in url:
        return "ok"

    return "unknow"


def check_single_account(page, login: str, password: str, answer: str) -> str:
    page.goto(URL_YA_AUTH, wait_until="domcontentloaded", timeout=60000)
    sleep(2)

    if not ensure_login_field(page):
        logger.error("Login field was not found for %s", login)
        return "unknow"

    page.locator("#passp-field-login").first.fill(login, timeout=10000)
    page.locator("#passp-field-login").first.press("Enter")
    sleep(1)

    hint_text = get_visible_hint_text(page)
    if hint_text:
        return map_hint_to_status(hint_text)

    try:
        page.locator("#passp-field-passwd").first.fill(password, timeout=10000)
        page.locator("#passp-field-passwd").first.press("Enter")
    except PlaywrightTimeout:
        logger.error("Password field was not found for %s", login)
        return "unknow"

    sleep(2)

    hint_text = get_visible_hint_text(page)
    if hint_text:
        return map_hint_to_status(hint_text)

    recovery_status = enter_secret_answer_if_present(page, answer)
    if recovery_status:
        return recovery_status

    # If password was accepted, Yandex often shows optional prompts.
    click_not_now_if_present(page)
    sleep(1)

    # Final check on mail page.
    page.goto(URL_YA_MAIL, wait_until="domcontentloaded", timeout=60000)
    sleep(2)
    return detect_post_login_status(page)


def save_state_and_cookies(context, login: str) -> str | None:
    state_dir = Path("system_files/browserforge_states")
    state_dir.mkdir(parents=True, exist_ok=True)
    safe_login = re.sub(r"[^a-zA-Z0-9._-]+", "_", login)
    state_path = state_dir / f"{safe_login}.json"
    try:
        state = context.storage_state(path=str(state_path))
        logger.info("State saved: %s", state_path)
        return json.dumps(state.get("cookies", []), ensure_ascii=False)
    except Exception as exc:
        logger.error("Failed to save state for %s: %s", login, exc)
        return None


def backup_excel_file(xlsx_path: Path) -> Path:
    backup_dir = Path("backups")
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = backup_dir / f"{xlsx_path.stem}_before_corp_check_{stamp}{xlsx_path.suffix}"
    shutil.copyfile(xlsx_path, backup_path)
    return backup_path


def check_corporate_yandex_mail_main(xlsx_path: str | None = None) -> None:
    logger.debug("Start function %s", inspect.currentframe().f_code.co_name)
    xlsx_file = Path(xlsx_path or PARAM_DICT.get("CORP_XLSX_FILE", DEFAULT_XLSX_FILE))
    proxy_file = Path(PARAM_DICT.get("CORP_PROXY_FILE", DEFAULT_PROXY_FILE))

    if not xlsx_file.exists():
        logger.error("Accounts file %s not found", xlsx_file)
        return

    backup_path = backup_excel_file(xlsx_file)
    logger.info("Backup created: %s", backup_path)

    proxy_cfg = load_proxy_from_file(proxy_file)
    proxy_dict = proxy_cfg.as_playwright_proxy() if proxy_cfg else None
    if proxy_cfg:
        logger.info("Proxy enabled from %s: %s", proxy_file, proxy_cfg.server)

    wb = load_workbook(xlsx_file)
    ws = wb.active

    start_row = 2 if has_header_row(ws) else 1
    row = start_row
    checked = 0
    deleted = 0

    max_rows_raw = PARAM_DICT.get("MAX_ROWS_TO_CHECK", "").strip()
    max_rows = int(max_rows_raw) if max_rows_raw.isdigit() else None

    with sync_playwright() as p:
        if not verify_proxy(p, proxy_dict):
            wb.close()
            return

        browser = p.chromium.launch(
            headless=PARAM_DICT.get("HEADLESS", "False") == "True",
            args=["--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=0"],
            proxy=proxy_dict,
        )

        while True:
            login_value = ws.cell(row=row, column=1).value
            if login_value is None or str(login_value).strip() == "":
                break

            login = str(login_value).strip()
            password = str(ws.cell(row=row, column=2).value or "").strip()
            answer = str(ws.cell(row=row, column=3).value or "").strip()

            logger.info("Checking row %s login=%s", row, login)

            status = "unknow"
            cookies_cell_value = None

            context = None
            page = None
            try:
                fp = FingerprintGenerator().generate()
                context = NewContext(browser, fingerprint=fp)
                page = context.new_page()
                status = check_single_account(page, login, password, answer)

                if status in SAVE_STATE_STATUSES:
                    cookies_cell_value = save_state_and_cookies(context, login)
            except Exception as exc:
                logger.error("Failed on login=%s row=%s: %s", login, row, exc)
            finally:
                if page:
                    try:
                        page.close()
                    except Exception:
                        pass
                if context:
                    try:
                        context.close()
                    except Exception:
                        pass

            ws.cell(row=row, column=4, value=status)
            if cookies_cell_value:
                ws.cell(row=row, column=5, value=cookies_cell_value)

            if status in DELETE_STATUSES:
                ws.delete_rows(row, 1)
                deleted += 1
                logger.info("Row deleted for %s (status=%s)", login, status)
            else:
                row += 1

            checked += 1

            if checked % 10 == 0:
                wb.save(xlsx_file)
                logger.info("Progress saved: checked=%s deleted=%s", checked, deleted)

            if max_rows and checked >= max_rows:
                logger.info("MAX_ROWS_TO_CHECK reached: %s", max_rows)
                break

        browser.close()

    wb.save(xlsx_file)
    wb.close()
    logger.info("Done. checked=%s deleted=%s", checked, deleted)


if __name__ == "__main__":
    start_time = time()
    logging.basicConfig(
        handlers=[logging.StreamHandler()],
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    check_corporate_yandex_mail_main()
    print(f"Completed in {round(time() - start_time, 0)} sec")
