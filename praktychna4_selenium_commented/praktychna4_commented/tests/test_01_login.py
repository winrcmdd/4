"""
=============================================================================
ФАЙЛ: tests/test_01_login.py
ПРИЗНАЧЕННЯ: Тести для Завдання 1 — тестування форми входу.
САЙТ: https://the-internet.herokuapp.com/login
КІЛЬКІСТЬ ТЕСТІВ: 11
=============================================================================
Коректні дані для входу:
  - Логін: tomsmith
  - Пароль: SuperSecretPassword!

Техніки тест-дизайну, що використовуються:
  1) Еквівалентне розбиття — розділяємо дані на класи:
     - Валідний клас: правильний логін + правильний пароль
     - Невалідний клас: неправильний логін, неправильний пароль, обидва неправильні
  2) Аналіз граничних значень:
     - Порожні поля (0 символів — нижня межа)
     - Дуже довгий логін (500 символів — верхня межа)
     - Спеціальні символи (SQL ін'єкція)
=============================================================================
"""

# --- Імпорт бібліотек ---
import pytest                           # Фреймворк тестування
from pages.login_page import LoginPage  # Імпортуємо POM-клас сторінки логіну


class TestLoginForm:
    """Клас з тестами для форми авторизації. Всі тести об'єднані в один клас."""

    # =============================================
    # ПОЗИТИВНІ ТЕСТИ (валідні дані — очікуємо успіх)
    # =============================================

    def test_successful_login(self, driver):
        """
        Тест 1: Успішний вхід з коректними даними.
        Вводимо правильний логін і пароль → перевіряємо повідомлення про успіх.
        Техніка: еквівалентне розбиття (валідний клас).
        """
        page = LoginPage(driver)                                # Створюємо об'єкт сторінки логіну
        page.open()                                             # Відкриваємо сторінку у браузері
        page.login("tomsmith", "SuperSecretPassword!")          # Вводимо правильні дані і натискаємо Login

        message = page.get_flash_message()                      # Отримуємо текст повідомлення
        assert "You logged into a secure area!" in message      # Перевіряємо що повідомлення містить текст успіху
        assert page.is_logout_button_visible()                  # Перевіряємо що з'явилась кнопка Logout

    def test_successful_login_shows_logout_button(self, driver):
        """
        Тест 2: Після успішного входу відображається кнопка Logout.
        Перевіряємо що після логіну користувач бачить можливість вийти.
        """
        page = LoginPage(driver)
        page.open()
        page.login("tomsmith", "SuperSecretPassword!")

        # assert з повідомленням — якщо тест впаде, покаже цей текст
        assert page.is_logout_button_visible(), "Кнопка Logout не відображається після входу"

    # =============================================
    # НЕГАТИВНІ ТЕСТИ (невалідні дані — очікуємо помилку)
    # =============================================

    def test_invalid_username(self, driver):
        """
        Тест 3: Вхід з невірним ім'ям користувача.
        Техніка: еквівалентне розбиття (невалідний клас — неправильний логін).
        """
        page = LoginPage(driver)
        page.open()
        page.login("wronguser", "SuperSecretPassword!")         # Неправильний логін, правильний пароль

        message = page.get_flash_message()
        assert "Your username is invalid!" in message           # Перевіряємо повідомлення про невірний логін

    def test_invalid_password(self, driver):
        """
        Тест 4: Вхід з невірним паролем.
        Техніка: еквівалентне розбиття (невалідний клас — неправильний пароль).
        """
        page = LoginPage(driver)
        page.open()
        page.login("tomsmith", "wrongpassword")                 # Правильний логін, неправильний пароль

        message = page.get_flash_message()
        assert "Your password is invalid!" in message           # Перевіряємо повідомлення про невірний пароль

    def test_both_invalid(self, driver):
        """
        Тест 5: Вхід з невірним логіном та паролем одночасно.
        Техніка: еквівалентне розбиття (обидва поля невалідні).
        """
        page = LoginPage(driver)
        page.open()
        page.login("wronguser", "wrongpassword")                # Обидва неправильні

        message = page.get_flash_message()
        assert "Your username is invalid!" in message           # Спочатку перевіряється логін

    # =============================================
    # ГРАНИЧНІ ЗНАЧЕННЯ (boundary value analysis)
    # =============================================

    def test_empty_username(self, driver):
        """
        Тест 6: Порожнє ім'я користувача.
        Техніка: граничне значення — 0 символів (нижня межа).
        """
        page = LoginPage(driver)
        page.open()
        page.login("", "SuperSecretPassword!")                  # Порожній логін

        message = page.get_flash_message()
        assert "Your username is invalid!" in message

    def test_empty_password(self, driver):
        """
        Тест 7: Порожній пароль.
        Техніка: граничне значення — 0 символів (нижня межа).
        """
        page = LoginPage(driver)
        page.open()
        page.login("tomsmith", "")                              # Порожній пароль

        message = page.get_flash_message()
        assert "Your password is invalid!" in message

    def test_both_empty(self, driver):
        """
        Тест 8: Обидва поля порожні.
        Техніка: граничне значення — обидва поля 0 символів.
        """
        page = LoginPage(driver)
        page.open()
        page.login("", "")                                      # Обидва порожні

        message = page.get_flash_message()
        assert "Your username is invalid!" in message

    def test_long_username(self, driver):
        """
        Тест 9: Дуже довге ім'я (500 символів).
        Техніка: граничне значення — верхня межа (надмірно довгий ввід).
        "a" * 500 створює рядок з 500 літер "a".
        """
        page = LoginPage(driver)
        page.open()
        page.login("a" * 500, "SuperSecretPassword!")           # 500 символів "a"

        message = page.get_flash_message()
        assert "Your username is invalid!" in message

    def test_special_characters_username(self, driver):
        """
        Тест 10: Спеціальні символи у логіні (спроба SQL ін'єкції).
        Техніка: граничне значення — спеціальні символи.
        Перевіряємо що сайт захищений від SQL ін'єкцій.
        """
        page = LoginPage(driver)
        page.open()
        page.login("' OR 1=1 --", "password")                  # SQL ін'єкція як логін

        message = page.get_flash_message()
        assert "Your username is invalid!" in message           # Сайт відхилив — захист працює

    def test_page_title(self, driver):
        """
        Тест 11: Перевірка заголовку сторінки у вкладці браузера.
        Базова перевірка що сторінка завантажилась правильно.
        """
        page = LoginPage(driver)
        page.open()

        # driver.title — заголовок вкладки браузера (тег <title> у HTML)
        assert "The Internet" in driver.title
