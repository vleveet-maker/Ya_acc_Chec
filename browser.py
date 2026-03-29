"""РњРѕРґСѓР»СЊ РґР»СЏ СЂР°Р±РѕС‚С‹ СЃ Р±СЂР°СѓР·РµСЂРѕРј.
РЎРѕР·РґР°РЅРёРµ СЌРєР·РµРјРїР»СЏСЂР° РґСЂР°Р№РІРµСЂР°.
"""
import random

from selenium.webdriver import Proxy
from selenium.webdriver.common.proxy import ProxyType
# pip install selenium-stealth
from selenium_stealth import stealth
# pip install selenium
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# pip install fake-useragent
from fake_useragent import UserAgent

# pip install undetected-chromedriver
import undetected_chromedriver as uc

import logging  # РРјРїРѕСЂС‚РёСЂСѓРµРј Р±РёР±Р»РёРѕС‚РµРєСѓ РґР»СЏ Р±РµР·РѕРїР°СЃРЅРѕРіРѕ С…СЂР°РЅРµРЅРёСЏ Р»РѕРіРѕРІ

# РЈСЃС‚Р°РЅРѕРІР»РµРЅС‹ РЅР°СЃС‚СЂРѕР№РєРё Р»РѕРіРіРµСЂР° РґР»СЏ С‚РµРєСѓС‰РµРіРѕ С„Р°Р№Р»Р°
# Р’ РїРµСЂРµРјРµРЅРЅРѕР№ __name__ С…СЂР°РЅРёС‚СЃСЏ РёРјСЏ РїР°РєРµС‚Р°;
# Р­С‚Рѕ Р¶Рµ РёРјСЏ Р±СѓРґРµС‚ РїСЂРёСЃРІРѕРµРЅРѕ Р»РѕРіРіРµСЂСѓ.
# Р­С‚Рѕ РёРјСЏ Р±СѓРґРµС‚ РїРµСЂРµРґР°РІР°С‚СЊСЃСЏ РІ Р»РѕРіРё, РІ Р°СЂРіСѓРјРµРЅС‚ %(name)
logger = logging.getLogger(__name__)
import inspect  # Р”Р»СЏ РёРјРµРЅРё С„СѓРЅРєС†РёРё

from txt_utils import read_parameters_from_txt_file_and_add_to_dict

PARAM_DICT = read_parameters_from_txt_file_and_add_to_dict(file_name='config.txt')

# - РџРѕРґРєР»СЋС‡РµРЅРёРµ РјРѕРґСѓР»РµР№ -
from config import USE_RANDOM_FAKE_USER_AGENT, USER_AGENT_MY_GOOGLE_CHROME, \
    USE_UNDETECTED_CHROMEDRIVER, USE_SELENIUM_STEALTH, DISABLE_AUTO_OPTIONS_SELENIUM, \
    PARAMETER_ANSWER_A_SECRET_QUESTION, SLOW_INTERNET


# HEADLESS, PARAMETER_CHANGE_PASSWORD


def init_driver() -> webdriver:
    """РЎРѕР·РґР°РЅРёРµ Р±СЂР°СѓР·РµСЂР° (РґСЂР°Р№РІРµСЂР°).
    
    - РЎРѕР·РґР°РЅРёРµ СЌРєР·РµРјРїР»СЏСЂР° UserAgent (СЃ РїРѕРјРѕС‰СЊСЋ Р±РёР±Р»РёРѕС‚РµРєРё fake_user_agent);
    - Р”РѕР±Р°РІР»РµРЅРёРµ Р°СЂРіСѓРјРµРЅС‚РѕРІ РІ СЌРєР·РµРјРїР»СЏСЂ Options РґР»СЏ Р±СЂР°СѓР·РµСЂР° (РґСЂР°Р№РІРµСЂР°);
    - РЎРѕР·РґР°РЅРёРµ Р±СЂР°СѓР·РµСЂР° (СЌРєР·РµРјРїР»СЏСЂР° webdriver) СЃ РЅСѓР¶РЅС‹РјРё РѕРїС†РёСЏРјРё.
    """
    logger.debug(f'Р—Р°РїСѓСЃРє С„СѓРЅРєС†РёРё {inspect.currentframe().f_code.co_name} - РёРЅРёС†РёР°Р»РёР·Р°С†РёСЏ Р±СЂР°СѓР·РµСЂР°.')
    # РЎРѕР·РґР°РЅРёРµ СЌРєР·РµРјРїР»СЏСЂР° UserAgent
    ua = UserAgent()  # (browsers=['chrome',])
    if USE_RANDOM_FAKE_USER_AGENT:
        fake_user_agent = ua.random  # (СЃ РїРѕРјРѕС‰СЊСЋ Р±РёР±Р»РёРѕС‚РµРєРё fake_user_agent)
    else:
        # РР·РјРµРЅРµРЅРёРµ СЃР»СѓС‡Р°Р№РЅРѕРіРѕ СЋР·РµСЂ Р°РіРµРЅС‚Р° РЅР° СЃРІРѕР№ chrome mac os (РґР»СЏ С‚РµСЃС‚Р°)
        fake_user_agent = USER_AGENT_MY_GOOGLE_CHROME
    logger.debug(f'РЎРѕР·РґР°РЅ user agent: {fake_user_agent}')

    # РћРїС†РёРё РґР»СЏ Р±СЂР°СѓР·РµСЂР° (РґСЂР°Р№РІРµСЂР°)
    options = Options()

    """
     РџРѕР»СѓС‡Р°РµС‚ СЃР»СѓС‡Р°Р№РЅСѓСЋ СЃС‚СЂРѕРєСѓ РёР· С„Р°Р№Р»Р° proxy.txt СЃ РґР°РЅРЅС‹РјРё РїСЂРѕРєСЃРё.

     Р’РѕР·РІСЂР°С‰Р°РµС‚ РєРѕСЂС‚РµР¶ СЃ IP-Р°РґСЂРµСЃРѕРј, РїРѕСЂС‚РѕРј, Р»РѕРіРёРЅРѕРј Рё РїР°СЂРѕР»РµРј.
     """
    # proxy_ip, proxy_port, proxy_login, proxy_password = None
    # try:
    #     with open('proxy.txt', 'r') as f:
    #         lines = f.readlines()
    #         random_line = random.choice(lines)
    #         proxy_ip, proxy_port, proxy_login, proxy_password = random_line.strip().split(':')
    #
    # except FileNotFoundError:
    #     print("Р¤Р°Р№Р» proxy.txt РЅРµ РЅР°Р№РґРµРЅ.")
    #
    # # proxy_ip, proxy_port, proxy_login, proxy_password = get_random_proxy()
    #
    # if proxy_ip is not None:
    #     # РќР°СЃС‚СЂРѕР№РєР° РѕРїС†РёР№ Chrome
    #     # options = Options()
    #
    #     # РЈСЃС‚Р°РЅРѕРІРєР° РїСЂРѕРєСЃРё
    #     # options.add_argument(f'--proxy-server=http://{proxy_ip}:{proxy_port}')
    #     # options.add_argument(f'--proxy-auth={proxy_login}:{proxy_password}')
    #     options.add_argument(f'--proxy-server=http://{proxy_login}:{proxy_password}@{proxy_ip}:{proxy_port}')
    # proxy-server=http://mylogin:mypassword@myproxy.com:8080
    # options.add_argument('--proxy-server=http://your_proxy_ip:your_proxy_port')

    # http://proxy_user:proxy_password@proxy.example.com:12565
    # https://proxy-provider.example/change-ip?proxy_key=YOUR_KEY
    # options = {
    #     'proxy': {
    #         'http': 'http://proxy_user:proxy_password@proxy.example.com:12565'}
    # }
    # # РќР°СЃС‚СЂРѕР№РєРё proxy
    # proxy_address = "http://proxy.example.com"  # Р’СЃС‚Р°РІСЊС‚Рµ Р°РґСЂРµСЃ РІР°С€РµРіРѕ proxy
    # proxy_port = 12565  # Р’СЃС‚Р°РІСЊС‚Рµ РїРѕСЂС‚ РІР°С€РµРіРѕ proxy
    # proxy_username = "proxy_user"  # Р’СЃС‚Р°РІСЊС‚Рµ Р»РѕРіРёРЅ РІР°С€РµРіРѕ proxy
    # proxy_password = "proxy_password"  # Р’СЃС‚Р°РІСЊС‚Рµ РїР°СЂРѕР»СЊ РІР°С€РµРіРѕ proxy
    # #
    # # # РЎРѕР·РґР°РµРј РѕРїС†РёРё РґР»СЏ Selenium
    # # options = Options()
    # #
    # # # Р”РѕР±Р°РІР»СЏРµРј РЅР°СЃС‚СЂРѕР№РєРё proxy
    # options.add_argument(f"proxy-server={proxy_address}:{proxy_port}")
    # options.add_argument(f"proxy-user={proxy_username}")
    # options.add_argument(f"proxy-password={proxy_password}")
    # # proxy = 'http://proxy_user:proxy_password@proxy.example.com:12565'
    # # options.add_argument(f"--proxy={proxy}")

    # options.proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'http.proxy:1234'})

    # seleniumwire_options = {
    #     "proxy": {
    #         "http": "http://proxy_user:proxy_password@proxy.example.com:12565"
    #         # "https": proxy_url
    #     }
    # }

    # proxy_server = Proxy({
    #     'proxyType': ProxyType.MANUAL,
    #     'httpProxy': 'proxy.example.com:12565',
    #     # 'ftpProxy': 'ftp.proxy:1234',
    #     # 'sslProxy': 'https.proxy:1234',
    #     # 'noProxy': 'localhost, 127.0.0.1, 10.0.0.0/8',
    #     'auth': {'username': 'proxy_user', 'password': 'proxy_password'},
    # })
    # options.proxy = proxy_server

    options.add_argument(f'user-agent={fake_user_agent}')
    logger.debug('РІ options РґРѕР±Р°РІР»РµРЅ fake_user_agent')

    # Р’РєР»СЋС‡РµРЅРёРµ СЂРµР¶РёРјР° РёРЅРєРѕРіРЅРёС‚Рѕ (РґР»СЏ chrome)
    # options.add_argument("--incognito")

    # РћС‚РєР»СЋС‡РµРЅРёРµ СЂРµР¶РёРјР° Webdriver
    options.add_argument(f'--disable-blink-features=AutomationControlled')
    logger.debug('РІ options РћС‚РєР»СЋС‡РµРЅ СЂРµР¶РёРјР° Webdriver')

    # РћС‚РєР»СЋС‡РµРЅРёРµ РІСЃРїР»С‹РІР°СЋС‰РёС… РѕРєРѕРЅ chrome
    options.add_argument("--disable-infobars")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-extensions")
    # Pass the argument 1 to allow and 2 to block
    options.add_experimental_option(
        "prefs", {"profile.default_content_setting_values.notifications": 1}
    )

    # РЎРєСЂС‹С‚С‹Р№ СЂРµР¶РёРј headless mode
    if PARAM_DICT['HEADLESS'] == 'True':  # РЎС‚СЂРѕРєР°, С‚Р°Рє РєР°Рє РёР· С‚РµРєСЃС‚РѕРІРѕРіРѕ РєРѕРЅС„РёРіР°
        HEADLESS = False
        options.add_argument("--headless")
        logger.debug('РІ options РІРєР»СЋС‡РµРЅ СЃРєСЂС‹С‚С‹Р№ СЂРµР¶РёРј Р±СЂР°СѓР·РµСЂР°')
    elif PARAM_DICT['HEADLESS'] == 'False':
        HEADLESS = False

    # РїСѓС‚СЊ Рє chromedriver.exe (РјРѕР¶РЅРѕ Р·Р°РґР°С‚СЊ С‡РµСЂРµР· service)
    # s = Service(PATH_TO_FILE_DRIVER_CHROME)

    # ------ РћС‚РєР»СЋС‡РµРЅРёРµ Р°РІС‚РѕРјР°С‚РёР·РёСЂРѕРІР°РЅРЅРѕРіРѕ РџРћ -------
    options.add_argument("--disable-blink-features=AutomationControlled")

    # ------ РћС‚РєР»СЋС‡РµРЅРёРµ РЅР°РґРїРёСЃРё Р°РІС‚РѕРјР°С‚РёР·РёСЂРѕРІР°РЅРЅРѕРіРѕ РџРћ СЃРІРµСЂС…Сѓ -------
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    if USE_UNDETECTED_CHROMEDRIVER:
        # options_uc = uc.ChromeOptions()
        # options_uc.proxy = proxy_server
        # options_uc.proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'proxy.example.com:12565'})
        driver = uc.Chrome(headless=HEADLESS,
                           use_subprocess=False,
                           # options=options_uc
                           # seleniumwire_options=seleniumwire_options
                           )
    else:
        # РёРЅРёС†РёР°Р»РёР·РёСЂСѓРµРј РґСЂР°Р№РІРµСЂ СЃ РЅСѓР¶РЅС‹РјРё РѕРїС†РёСЏРјРё
        driver = webdriver.Chrome(
            options=options,
            # executable_path=PATH_TO_FILE_DRIVER_CHROME,
            # service=s,
        )

    driver.set_page_load_timeout(30)

    # Р”Р»СЏ С‚РѕРіРѕ, С‡С‚РѕР±С‹ РѕР±РѕР№С‚Рё Р·Р°С‰РёС‚Сѓ РїСЂРѕРІРµСЂРєРё Р±СЂР°СѓР·РµСЂР° РЅР° РёСЃРїРѕР»СЊР·РѕРІР°РЅРёРµ Р°РІС‚РѕРјР°С‚РёР·РёСЂРѕРІР°РЅРЅРѕРіРѕ РџРћ,
    # РћС‚РєР»СЋС‡РµРЅРёРµ РЅРµРєРѕС‚РѕСЂС‹С… РѕРїС†РёР№, РєРѕС‚РѕСЂС‹Рµ РїСЂРёСЃСѓС‚СЃС‚РІСѓСЋС‚ РІ Р±СЂР°СѓР·РµСЂРµ РїРѕРґ СѓРїСЂР°РІР»РµРЅРёРµРј Selenium
    if DISABLE_AUTO_OPTIONS_SELENIUM:
        driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            'source': '''
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;
        '''
        })
    if USE_SELENIUM_STEALTH:
        # РЅР°РґСЃС‚СЂРѕР№РєР° selenium-stealth, РїСЂРµРґРЅР°Р·РЅР°С‡РµРЅРЅР°СЏ РґР»СЏ СЃРєСЂС‹С‚РёСЏ СЃР»РµРґРѕРІ Р°РІС‚РѕРјР°С‚РёР·Р°С†РёРё
        stealth(driver=driver,
                user_agent=fake_user_agent,
                languages=["ru-RU", "ru"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
                run_on_insecure_origins=True,
                )

    return driver


def init_driver_proxy() -> webdriver:
    """РЎРѕР·РґР°РЅРёРµ Р±СЂР°СѓР·РµСЂР° (РґСЂР°Р№РІРµСЂР°).

    - РЎРѕР·РґР°РЅРёРµ СЌРєР·РµРјРїР»СЏСЂР° UserAgent (СЃ РїРѕРјРѕС‰СЊСЋ Р±РёР±Р»РёРѕС‚РµРєРё fake_user_agent);
    - Р”РѕР±Р°РІР»РµРЅРёРµ Р°СЂРіСѓРјРµРЅС‚РѕРІ РІ СЌРєР·РµРјРїР»СЏСЂ Options РґР»СЏ Р±СЂР°СѓР·РµСЂР° (РґСЂР°Р№РІРµСЂР°);
    - РЎРѕР·РґР°РЅРёРµ Р±СЂР°СѓР·РµСЂР° (СЌРєР·РµРјРїР»СЏСЂР° webdriver) СЃ РЅСѓР¶РЅС‹РјРё РѕРїС†РёСЏРјРё.
    """
    logger.debug(f'Р—Р°РїСѓСЃРє С„СѓРЅРєС†РёРё {inspect.currentframe().f_code.co_name} - РёРЅРёС†РёР°Р»РёР·Р°С†РёСЏ Р±СЂР°СѓР·РµСЂР°.')
    # РЎРѕР·РґР°РЅРёРµ СЌРєР·РµРјРїР»СЏСЂР° UserAgent
    ua = UserAgent()  # (browsers=['chrome',])
    if USE_RANDOM_FAKE_USER_AGENT:
        fake_user_agent = ua.random  # (СЃ РїРѕРјРѕС‰СЊСЋ Р±РёР±Р»РёРѕС‚РµРєРё fake_user_agent)
    else:
        # РР·РјРµРЅРµРЅРёРµ СЃР»СѓС‡Р°Р№РЅРѕРіРѕ СЋР·РµСЂ Р°РіРµРЅС‚Р° РЅР° СЃРІРѕР№ chrome mac os (РґР»СЏ С‚РµСЃС‚Р°)
        fake_user_agent = USER_AGENT_MY_GOOGLE_CHROME
    logger.debug(f'РЎРѕР·РґР°РЅ user agent: {fake_user_agent}')

    # РћРїС†РёРё РґР»СЏ Р±СЂР°СѓР·РµСЂР° (РґСЂР°Р№РІРµСЂР°)
    options = Options()

    """
     РџРѕР»СѓС‡Р°РµС‚ СЃР»СѓС‡Р°Р№РЅСѓСЋ СЃС‚СЂРѕРєСѓ РёР· С„Р°Р№Р»Р° proxy.txt СЃ РґР°РЅРЅС‹РјРё РїСЂРѕРєСЃРё.

     Р’РѕР·РІСЂР°С‰Р°РµС‚ РєРѕСЂС‚РµР¶ СЃ IP-Р°РґСЂРµСЃРѕРј, РїРѕСЂС‚РѕРј, Р»РѕРіРёРЅРѕРј Рё РїР°СЂРѕР»РµРј.
     """
    # proxy_ip, proxy_port, proxy_login, proxy_password = None
    # try:
    #     with open('proxy.txt', 'r') as f:
    #         lines = f.readlines()
    #         random_line = random.choice(lines)
    #         proxy_ip, proxy_port, proxy_login, proxy_password = random_line.strip().split(':')
    #
    # except FileNotFoundError:
    #     print("Р¤Р°Р№Р» proxy.txt РЅРµ РЅР°Р№РґРµРЅ.")
    #
    # # proxy_ip, proxy_port, proxy_login, proxy_password = get_random_proxy()
    #
    # if proxy_ip is not None:
    #     # РќР°СЃС‚СЂРѕР№РєР° РѕРїС†РёР№ Chrome
    #     # options = Options()
    #
    #     # РЈСЃС‚Р°РЅРѕРІРєР° РїСЂРѕРєСЃРё
    #     # options.add_argument(f'--proxy-server=http://{proxy_ip}:{proxy_port}')
    #     # options.add_argument(f'--proxy-auth={proxy_login}:{proxy_password}')
    #     options.add_argument(f'--proxy-server=http://{proxy_login}:{proxy_password}@{proxy_ip}:{proxy_port}')
    # proxy-server=http://mylogin:mypassword@myproxy.com:8080
    # options.add_argument('--proxy-server=http://your_proxy_ip:your_proxy_port')

    # http://proxy_user:proxy_password@proxy.example.com:12565
    # https://proxy-provider.example/change-ip?proxy_key=YOUR_KEY
    # options = {
    #     'proxy': {
    #         'http': 'http://proxy_user:proxy_password@proxy.example.com:12565'}
    # }
    # # РќР°СЃС‚СЂРѕР№РєРё proxy
    # proxy_address = "http://proxy.example.com"  # Р’СЃС‚Р°РІСЊС‚Рµ Р°РґСЂРµСЃ РІР°С€РµРіРѕ proxy
    # proxy_port = 12565  # Р’СЃС‚Р°РІСЊС‚Рµ РїРѕСЂС‚ РІР°С€РµРіРѕ proxy
    # proxy_username = "proxy_user"  # Р’СЃС‚Р°РІСЊС‚Рµ Р»РѕРіРёРЅ РІР°С€РµРіРѕ proxy
    # proxy_password = "proxy_password"  # Р’СЃС‚Р°РІСЊС‚Рµ РїР°СЂРѕР»СЊ РІР°С€РµРіРѕ proxy
    # #
    # # # РЎРѕР·РґР°РµРј РѕРїС†РёРё РґР»СЏ Selenium
    # # options = Options()
    # #
    # # # Р”РѕР±Р°РІР»СЏРµРј РЅР°СЃС‚СЂРѕР№РєРё proxy
    # options.add_argument(f"proxy-server={proxy_address}:{proxy_port}")
    # options.add_argument(f"proxy-user={proxy_username}")
    # options.add_argument(f"proxy-password={proxy_password}")
    # # proxy = 'http://proxy_user:proxy_password@proxy.example.com:12565'
    # # options.add_argument(f"--proxy={proxy}")

    # options.proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'http.proxy:1234'})

    # seleniumwire_options = {
    #     "proxy": {
    #         "http": "http://proxy_user:proxy_password@proxy.example.com:12565"
    #         # "https": proxy_url
    #     }
    # }

    # proxy_server = Proxy({
    #     'proxyType': ProxyType.MANUAL,
    #     'httpProxy': 'proxy.example.com:12565',
    #     # 'ftpProxy': 'ftp.proxy:1234',
    #     # 'sslProxy': 'https.proxy:1234',
    #     # 'noProxy': 'localhost, 127.0.0.1, 10.0.0.0/8',
    #     'auth': {'username': 'proxy_user', 'password': 'proxy_password'},
    # })
    # options.proxy = proxy_server
    # dc10.ibaldr.ru:8111
    # options.add_argument(f"proxy-server=dc10.ibaldr.ru:8111")

    options.add_argument(f'user-agent={fake_user_agent}')
    logger.debug('РІ options РґРѕР±Р°РІР»РµРЅ fake_user_agent')

    # Р’РєР»СЋС‡РµРЅРёРµ СЂРµР¶РёРјР° РёРЅРєРѕРіРЅРёС‚Рѕ (РґР»СЏ chrome)
    # options.add_argument("--incognito")

    # РћС‚РєР»СЋС‡РµРЅРёРµ СЂРµР¶РёРјР° Webdriver
    options.add_argument(f'--disable-blink-features=AutomationControlled')
    logger.debug('РІ options РћС‚РєР»СЋС‡РµРЅ СЂРµР¶РёРјР° Webdriver')

    # РћС‚РєР»СЋС‡РµРЅРёРµ РІСЃРїР»С‹РІР°СЋС‰РёС… РѕРєРѕРЅ chrome
    options.add_argument("--disable-infobars")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-extensions")
    # Pass the argument 1 to allow and 2 to block
    options.add_experimental_option(
        "prefs", {"profile.default_content_setting_values.notifications": 1}
    )

    # РЎРєСЂС‹С‚С‹Р№ СЂРµР¶РёРј headless mode
    if PARAM_DICT['HEADLESS'] == 'True':  # РЎС‚СЂРѕРєР°, С‚Р°Рє РєР°Рє РёР· С‚РµРєСЃС‚РѕРІРѕРіРѕ РєРѕРЅС„РёРіР°
        HEADLESS = False
        options.add_argument("--headless")
        logger.debug('РІ options РІРєР»СЋС‡РµРЅ СЃРєСЂС‹С‚С‹Р№ СЂРµР¶РёРј Р±СЂР°СѓР·РµСЂР°')
    elif PARAM_DICT['HEADLESS'] == 'False':
        HEADLESS = False

    # РїСѓС‚СЊ Рє chromedriver.exe (РјРѕР¶РЅРѕ Р·Р°РґР°С‚СЊ С‡РµСЂРµР· service)
    # s = Service(PATH_TO_FILE_DRIVER_CHROME)

    # ------ РћС‚РєР»СЋС‡РµРЅРёРµ Р°РІС‚РѕРјР°С‚РёР·РёСЂРѕРІР°РЅРЅРѕРіРѕ РџРћ -------
    options.add_argument("--disable-blink-features=AutomationControlled")

    # ------ РћС‚РєР»СЋС‡РµРЅРёРµ РЅР°РґРїРёСЃРё Р°РІС‚РѕРјР°С‚РёР·РёСЂРѕРІР°РЅРЅРѕРіРѕ РџРћ СЃРІРµСЂС…Сѓ -------
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    if USE_UNDETECTED_CHROMEDRIVER:
        # options_uc = uc.ChromeOptions()
        # options_uc.proxy = proxy_server
        # options_uc.proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'proxy.example.com:12565'})
        driver = uc.Chrome(headless=HEADLESS,
                           use_subprocess=False,
                           # options=options_uc
                           # seleniumwire_options=seleniumwire_options
                           )
    else:
        # РёРЅРёС†РёР°Р»РёР·РёСЂСѓРµРј РґСЂР°Р№РІРµСЂ СЃ РЅСѓР¶РЅС‹РјРё РѕРїС†РёСЏРјРё
        driver = webdriver.Chrome(
            options=options,
            # executable_path=PATH_TO_FILE_DRIVER_CHROME,
            # service=s,
        )

    driver.set_page_load_timeout(30)

    # Р”Р»СЏ С‚РѕРіРѕ, С‡С‚РѕР±С‹ РѕР±РѕР№С‚Рё Р·Р°С‰РёС‚Сѓ РїСЂРѕРІРµСЂРєРё Р±СЂР°СѓР·РµСЂР° РЅР° РёСЃРїРѕР»СЊР·РѕРІР°РЅРёРµ Р°РІС‚РѕРјР°С‚РёР·РёСЂРѕРІР°РЅРЅРѕРіРѕ РџРћ,
    # РћС‚РєР»СЋС‡РµРЅРёРµ РЅРµРєРѕС‚РѕСЂС‹С… РѕРїС†РёР№, РєРѕС‚РѕСЂС‹Рµ РїСЂРёСЃСѓС‚СЃС‚РІСѓСЋС‚ РІ Р±СЂР°СѓР·РµСЂРµ РїРѕРґ СѓРїСЂР°РІР»РµРЅРёРµРј Selenium
    if DISABLE_AUTO_OPTIONS_SELENIUM:
        driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            'source': '''
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;
        '''
        })
    if USE_SELENIUM_STEALTH:
        # РЅР°РґСЃС‚СЂРѕР№РєР° selenium-stealth, РїСЂРµРґРЅР°Р·РЅР°С‡РµРЅРЅР°СЏ РґР»СЏ СЃРєСЂС‹С‚РёСЏ СЃР»РµРґРѕРІ Р°РІС‚РѕРјР°С‚РёР·Р°С†РёРё
        stealth(driver=driver,
                user_agent=fake_user_agent,
                languages=["ru-RU", "ru"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
                run_on_insecure_origins=True,
                )

    return driver

