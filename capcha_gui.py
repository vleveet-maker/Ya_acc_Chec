import pyautogui
import time
from selenium import webdriver
from selenium.webdriver.common.by import By


def capcha_click(driver):
    # Найдите элемент, по которому хотите кликнуть
    # element = driver.find_element(By.CLASS_NAME, "CheckboxCaptcha-Checkbox") # CheckboxCaptcha-Button
    try:
        element = driver.find_element(By.CLASS_NAME, "CheckboxCaptcha-Button")  # CheckboxCaptcha-Button
    except:
        return

        # Получите размеры и координаты элемента
    element_location = element.location
    element_size = element.size

    # Вычислите координаты для клика (например, по центру элемента)
    # x = element_location['x'] + element_size['width'] / 2
    # y = element_location['y'] + element_size['height'] / 2
    x = element_location['x'] + 28
    y = element_location['y'] + 28

    # Перемещение мыши к вычисленным координатам и клик
    pyautogui.moveTo(x, y)  # Перемещение мыши
    pyautogui.click()  # Клик
