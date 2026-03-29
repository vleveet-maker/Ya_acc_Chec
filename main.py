"""Основной модуль - парсер.

Открывает в браузере страницу.
Авторизуется.
"""
import logging # Импортируем библиотеку для безопасного хранения логов
import inspect  # Для имени функции

from time import time

# # - Подключение модулей -
from config import DICT_WORK_MODES

from read_combined import read_combined_main
from check_yandex_accounts import check_yandex_accounts_main, change_password_for_ok_accs_main,\
    delete_unvalid_accounts_from_xlsx, set_password_app_main
from read_links import read_links_main
from autoru_send_messages import send_messages_main
from check_mailru_accounts import check_mailru_accounts_main, save_cookies_auto_ru, check_mailru_accounts_autoru
from converter_pkl_to_json import convert_pkl_to_json_files_from_dir


logger = logging.getLogger(__name__)


# PARAM_DICT = read_parameters_from_txt_file_and_add_to_dict()
# """Словарь с параметрами из файла config.txt"""


def main(*selected_work_mode :int) -> None:
    """Основная функция работы приложения auth_yandex"""
    logger.debug(f'Запуск функции {inspect.currentframe().f_code.co_name}')
    try:
        print(f'Выберите режим работы:')
        for key, mode in DICT_WORK_MODES.items():
            print(f'{key} - {mode}')
        selected_work_mode = int(input(f'Введите цифру: '))
        logger.info(f'Выбран режим {selected_work_mode} - {DICT_WORK_MODES[selected_work_mode]}')
        if selected_work_mode == 1:
            read_combined_main(1)
        elif selected_work_mode == 2:
            check_yandex_accounts_main()
        elif selected_work_mode == 3:
            read_links_main()
        elif selected_work_mode == 4:
            send_messages_main()
        elif selected_work_mode == 5:
            change_password_for_ok_accs_main()
        elif selected_work_mode == 6:
            delete_unvalid_accounts_from_xlsx()
        elif selected_work_mode == 7:
            set_password_app_main()
        elif selected_work_mode == 8:
            read_combined_main(8)
        elif selected_work_mode == 9:
            check_mailru_accounts_main()
        elif selected_work_mode == 10:
            convert_pkl_to_json_files_from_dir()
        elif selected_work_mode == 11:
            check_mailru_accounts_autoru()
        elif selected_work_mode not in DICT_WORK_MODES.keys():
            logger.debug(f'Выбранного режима "{selected_work_mode}" нет в списке {DICT_WORK_MODES}')
            print(f'Ошибка! Выбранного режима "{selected_work_mode}" не существует.'\
                f'Требуется перезагрузить программу.')
    except Exception as exc:
        logger.critical(exc)
        logger.critical(f'КРИТИЧЕСКАЯ ОШИБКА: при выполнении функции {inspect.currentframe().f_code.co_name}. Требуется перезапуск программы.')



if __name__ == '__main__':
    start_time = time()
    # Здесь задана глобальная конфигурация для всех логгеров
    logging.basicConfig(
        handlers=[logging.StreamHandler()],
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        # filename='main.log',
        # filemode='w'
        # w — содержимое файла перезаписывается при каждом запуске программы;
        # x — создать файл и записывать логи в него; если файл с таким именем уже существует — возникнет ошибка;
        # a — дописывать новые логи в конец указанного файла.
    )
    
    main()

    print('\n\n')
    print(f'Время ожидания составило {round((time() - start_time), 0)} сек')
    print('[!] Программа выполнена.')
