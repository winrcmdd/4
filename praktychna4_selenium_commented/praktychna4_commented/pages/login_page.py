"""
=============================================================================
ФАЙЛ: pages/login_page.py
ПРИЗНАЧЕННЯ: Page Object Model (POM) для сторінки логіну.
             Описує ВСІ елементи сторінки та ДІЇ, які можна з ними виконати.
САЙТ: https://the-internet.herokuapp.com/login
ВИКОРИСТОВУЄТЬСЯ У: tests/test_01_login.py (Завдання 1)
=============================================================================
POM (Page Object Model) — це патерн проєктування, де кожна веб-сторінка
описується окремим класом. Клас містить:
  - Локатори (адреси) елементів на сторінці
  - Методи для взаємодії з цими елементами
Це дозволяє відокремити логіку тестів від деталей сторінки.
=============================================================================
"""

# --- Імпорт бібліотек Selenium ---
from selenium.webdriver.common.by import By              # Способи пошуку елементів (By.ID, By.CSS_SELECTOR тощо)
from selenium.webdriver.support.ui import WebDriverWait  # Явне очікування елементів
from selenium.webdriver.support import expected_conditions as EC  # Умови очікування (видимість, клікабельність)


class LoginPage:
    """
    POM-клас для сторінки авторизації The Internet (Herokuapp).
    Містить локатори елементів та методи для взаємодії з формою логіну.
    """

    # URL сторінки логіну — константа, яку використовує метод open()
    URL = "https://the-internet.herokuapp.com/login"

    # ==================== ЛОКАТОРИ ЕЛЕМЕНТІВ ====================
    # Кожен локатор — це кортеж (тип_пошуку, значення)
    # By.ID — пошук елемента за атрибутом id у HTML
    # By.CSS_SELECTOR — пошук за CSS-селектором

    USERNAME_FIELD = (By.ID, "username")                          # Поле введення логіну (id="username")
    PASSWORD_FIELD = (By.ID, "password")                          # Поле введення пароля (id="password")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")     # Кнопка "Login" (тип submit)
    FLASH_MESSAGE = (By.ID, "flash")                              # Повідомлення про результат (успіх/помилка)
    LOGOUT_BUTTON = (By.CSS_SELECTOR, "a[href='/logout']")        # Кнопка "Logout" (посилання на /logout)

    def __init__(self, driver):
        """
        Конструктор класу. Приймає об'єкт WebDriver (браузер)
        і зберігає його для подальшого використання у методах.
        """
        self.driver = driver  # Зберігаємо посилання на браузер

    def open(self):
        """Відкрити сторінку логіну у браузері."""
        self.driver.get(self.URL)  # Переходимо за URL
        return self                # Повертаємо self для ланцюжкових викликів (method chaining)

    def enter_username(self, username):
        """Ввести ім'я користувача у поле логіну."""
        field = self.driver.find_element(*self.USERNAME_FIELD)  # Знаходимо поле за локатором (*розпаковує кортеж)
        field.clear()                                           # Очищаємо поле від попереднього тексту
        field.send_keys(username)                               # Вводимо текст у поле
        return self

    def enter_password(self, password):
        """Ввести пароль у відповідне поле."""
        field = self.driver.find_element(*self.PASSWORD_FIELD)  # Знаходимо поле пароля
        field.clear()                                           # Очищаємо поле
        field.send_keys(password)                               # Вводимо пароль
        return self

    def click_login(self):
        """Натиснути кнопку Login для відправки форми."""
        self.driver.find_element(*self.LOGIN_BUTTON).click()    # Знаходимо кнопку і клікаємо по ній
        return self

    def login(self, username, password):
        """
        Виконати повний процес логіну: ввести логін, пароль і натиснути кнопку.
        Це комбінований метод, який викликає три попередніх.
        """
        self.enter_username(username)   # Крок 1: ввести логін
        self.enter_password(password)   # Крок 2: ввести пароль
        self.click_login()              # Крок 3: натиснути Login
        return self

    def get_flash_message(self):
        """
        Отримати текст повідомлення (успіх або помилка) після спроби логіну.
        Використовує явне очікування — чекає до 5 секунд поки повідомлення стане видимим.
        """
        wait = WebDriverWait(self.driver, 5)                                    # Створюємо об'єкт очікування (макс 5 сек)
        element = wait.until(EC.visibility_of_element_located(self.FLASH_MESSAGE))  # Чекаємо поки елемент стане видимим
        return element.text.strip()                                             # Повертаємо текст без зайвих пробілів

    def is_logout_button_visible(self):
        """
        Перевірити чи видно кнопку Logout.
        Якщо видно — значить логін був успішним.
        Повертає True або False.
        """
        try:
            wait = WebDriverWait(self.driver, 5)                                    # Чекаємо до 5 секунд
            wait.until(EC.visibility_of_element_located(self.LOGOUT_BUTTON))        # Шукаємо кнопку Logout
            return True                                                             # Знайдено — повертаємо True
        except:
            return False                                                            # Не знайдено — повертаємо False
