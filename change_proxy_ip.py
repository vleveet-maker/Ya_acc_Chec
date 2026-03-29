import ipaddress
from time import sleep

import requests


def change_proxy_ip():
    url_check_ip = 'http://api.ipify.org/'
    cur_ip = requests.get(url_check_ip).text
    new_ip = ''

    print('current: ' + cur_ip)

    while True:
        try:
            requests.get(
                'http://81.200.155.214/?proxy_key=5ebd0cfcce91963ff6a9d7f02148babc',
                timeout=2)
        except:
            sleep(6)

        try:
            new_ip = requests.get(url_check_ip).text
            ipaddress.ip_address(new_ip)
            if new_ip != cur_ip:
                print('new: ' + new_ip)
                break
        except:
            pass


if __name__ == '__main__':
    change_proxy_ip()
