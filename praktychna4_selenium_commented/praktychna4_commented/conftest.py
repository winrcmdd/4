"""
=============================================================================
ФАЙЛ: conftest.py
ПРИЗНАЧЕННЯ: Головний конфігураційний файл PyTest.
             Містить фікстури (fixtures) — спільні налаштування для всіх тестів.
             Також реалізує Завдання 4* — автоматичне створення скріншотів
             при падінні тестів.
=============================================================================
Цей файл автоматично підхоплюється PyTest при запуску.
Фікстура "driver" створює браузер Chrome перед кожним тестом
і закриває його після завершення тесту.
=============================================================================
"""

# --- Імпорт необхідних бібліотек ---
import pytest                                       # Фреймворк для тестування
import os                                           # Робота з файловою системою (шляхи, папки)
from datetime import datetime                       # Отримання поточної дати/часу для назви скріншотів
from selenium import webdriver                      # Selenium WebDriver — керування браузером
from selenium.webdriver.chrome.options import Options   # Налаштування Chrome (параметри запуску)
from selenium.webdriver.chrome.service import Service   # Сервіс для запуску ChromeDriver


# --- Шлях до папки screenshots/ для збереження скріншотів при помилках ---
# os.path.dirname(__file__) — папка, де знаходиться цей файл (корінь проєкту)
# os.path.join — з'єднує шлях: корінь_проєкту + "screenshots"
SCREENSHOTS_DIR = os.path.join(os.path.dirname(__file__), "screenshots")

# Створюємо папку screenshots/, якщо її ще не існує (exist_ok=True — не видає помилку якщо вже є)
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)


# --- ФІКСТУРА: створення браузера для кожного тесту ---
# @pytest.fixture — декоратор, який позначає функцію як фікстуру PyTest
# scope="function" — браузер створюється ЗАНОВО для кожного тесту (ізоляція)
@pytest.fixture(scope="function")
def driver():
    """
    Фікстура для створення та закриття браузера перед/після кожного тесту.
    Кожен тест отримує свій чистий екземпляр Chrome.
    """
    # Створюємо об'єкт налаштувань Chrome
    chrome_options = Options()

    # --start-maximized — відкрити браузер на повний екран
    chrome_options.add_argument("--start-maximized")

    # --disable-notifications — вимкнути спливаючі сповіщення браузера
    chrome_options.add_argument("--disable-notifications")

    # --no-sandbox — вимкнути пісочницю Chrome (потрібно для деяких серверів)
    chrome_options.add_argument("--no-sandbox")

    # --disable-dev-shm-usage — вимкнути використання /dev/shm (запобігає помилкам пам'яті)
    chrome_options.add_argument("--disable-dev-shm-usage")

    # Створюємо екземпляр браузера Chrome з заданими налаштуваннями
    # Selenium автоматично знайде та завантажить потрібний ChromeDriver
    browser = webdriver.Chrome(options=chrome_options)

    # Встановлюємо неявне очікування 10 секунд
    # Це означає: якщо елемент не знайдено одразу, Selenium буде чекати до 10 сек
    browser.implicitly_wait(10)

    # yield — повертає браузер тесту і ЧЕКАЄ поки тест завершиться
    # Все що після yield — виконується ПІСЛЯ тесту (cleanup/teardown)
    yield browser

    # Закриваємо браузер після завершення тесту
    browser.quit()


# --- ЗАВДАННЯ 4*: Автоматичне створення скріншотів при падінні тесту ---
# @pytest.hookimpl — хук (hook) PyTest, який перехоплює результат кожного тесту
# tryfirst=True — цей хук виконується першим серед інших хуків
# hookwrapper=True — дозволяє отримати результат тесту через yield
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Хук PyTest, який автоматично робить скріншот браузера,
    якщо тест завершився з помилкою (FAILED).
    Скріншот зберігається у папку screenshots/ з назвою:
    FAIL_<назва_тесту>_<дата_час>.png
    """
    # yield — чекаємо поки PyTest сформує звіт про тест
    outcome = yield

    # Отримуємо результат тесту (passed/failed/error)
    report = outcome.get_result()

    # Перевіряємо: чи це фаза виконання тесту ("call") І чи тест впав (failed)
    # report.when == "call" — фаза виконання (не setup і не teardown)
    # report.failed — тест завершився з помилкою
    if report.when == "call" and report.failed:

        # Отримуємо об'єкт driver (браузер) з аргументів тесту
        driver = item.funcargs.get("driver")

        # Якщо браузер доступний — робимо скріншот
        if driver:
            # Формуємо мітку часу: 20260423_143025 (рік-місяць-день_години-хвилини-секунди)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            # Отримуємо назву тесту, наприклад: test_successful_login
            test_name = item.name

            # Формуємо назву файлу: FAIL_test_successful_login_20260423_143025.png
            filename = f"FAIL_{test_name}_{timestamp}.png"

            # Повний шлях до файлу скріншоту
            filepath = os.path.join(SCREENSHOTS_DIR, filename)

            # Зберігаємо скріншот поточного стану браузера
            driver.save_screenshot(filepath)

            # Виводимо повідомлення у консоль про збережений скріншот
            print(f"\n[СКРІНШОТ ПОМИЛКИ] Збережено: {filepath}")
