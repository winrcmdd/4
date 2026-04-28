"""
=============================================================================
ФАЙЛ: pages/search_page.py
ПРИЗНАЧЕННЯ: Page Object Model (POM) для тестового інтернет-магазину SauceDemo.
             Містить ДВА класи:
             1) SauceDemoLoginPage — сторінка логіну магазину
             2) ProductsPage — сторінка товарів (пошук, фільтрація, сортування, кошик)
САЙТ: https://www.saucedemo.com
ВИКОРИСТОВУЄТЬСЯ У: tests/test_03_ecommerce.py (Завдання 3)
=============================================================================
SauceDemo — це спеціальний тестовий сайт інтернет-магазину.
Логін: standard_user / secret_sauce
На сайті є 6 товарів, сортування, кошик.
=============================================================================
"""

# --- Імпорт бібліотек ---
from selenium.webdriver.common.by import By              # Способи пошуку елементів
from selenium.webdriver.support.ui import WebDriverWait, Select  # Очікування + робота з випадаючими списками
from selenium.webdriver.support import expected_conditions as EC  # Умови очікування


class SauceDemoLoginPage:
    """
    POM-клас для сторінки логіну SauceDemo.
    Використовується для авторизації перед тестуванням товарів.
    """

    # URL сторінки логіну магазину
    URL = "https://www.saucedemo.com/"

    # Локатори елементів сторінки логіну
    USERNAME_FIELD = (By.ID, "user-name")                       # Поле введення логіну
    PASSWORD_FIELD = (By.ID, "password")                        # Поле введення пароля
    LOGIN_BUTTON = (By.ID, "login-button")                      # Кнопка "Login"
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")    # Повідомлення про помилку

    def __init__(self, driver):
        """Конструктор: зберігає посилання на браузер."""
        self.driver = driver

    def open(self):
        """Відкрити сторінку логіну магазину."""
        self.driver.get(self.URL)
        return self

    def login(self, username="standard_user", password="secret_sauce"):
        """
        Виконати логін на сайт.
        За замовчуванням використовує стандартного тестового користувача.
        """
        self.driver.find_element(*self.USERNAME_FIELD).clear()              # Очищаємо поле логіну
        self.driver.find_element(*self.USERNAME_FIELD).send_keys(username)  # Вводимо логін
        self.driver.find_element(*self.PASSWORD_FIELD).clear()              # Очищаємо поле пароля
        self.driver.find_element(*self.PASSWORD_FIELD).send_keys(password)  # Вводимо пароль
        self.driver.find_element(*self.LOGIN_BUTTON).click()                # Натискаємо кнопку Login
        return self


class ProductsPage:
    """
    POM-клас для сторінки товарів SauceDemo.
    Містить методи для: перегляду товарів, пошуку за назвою,
    фільтрації за ціною, сортування та роботи з кошиком.
    """

    # ==================== ЛОКАТОРИ ЕЛЕМЕНТІВ ====================
    PAGE_TITLE = (By.CSS_SELECTOR, ".title")                           # Заголовок сторінки ("Products")
    PRODUCT_ITEMS = (By.CSS_SELECTOR, ".inventory_item")               # Всі картки товарів
    PRODUCT_NAMES = (By.CSS_SELECTOR, ".inventory_item_name")          # Назви товарів
    PRODUCT_PRICES = (By.CSS_SELECTOR, ".inventory_item_price")        # Ціни товарів
    PRODUCT_DESCRIPTIONS = (By.CSS_SELECTOR, ".inventory_item_desc")   # Описи товарів
    SORT_DROPDOWN = (By.CSS_SELECTOR, ".product_sort_container")       # Випадаючий список сортування
    ADD_TO_CART_BUTTONS = (By.CSS_SELECTOR, "button[id^='add-to-cart']")  # Кнопки "Add to cart"
    REMOVE_BUTTONS = (By.CSS_SELECTOR, "button[id^='remove']")        # Кнопки "Remove" (видалити з кошика)
    CART_BADGE = (By.CSS_SELECTOR, ".shopping_cart_badge")             # Лічильник товарів у кошику (число)
    CART_LINK = (By.CSS_SELECTOR, ".shopping_cart_link")               # Посилання на кошик
    BURGER_MENU = (By.ID, "react-burgerMenu-btn")                     # Кнопка бургер-меню
    SIDEBAR_LINKS = (By.CSS_SELECTOR, ".bm-item-list a")              # Посилання у бічному меню

    def __init__(self, driver):
        """Конструктор: зберігає посилання на браузер."""
        self.driver = driver

    # ==================== МЕТОДИ ОТРИМАННЯ ІНФОРМАЦІЇ ====================

    def get_page_title(self):
        """Отримати заголовок сторінки (очікується 'Products')."""
        return self.driver.find_element(*self.PAGE_TITLE).text

    def get_all_product_names(self):
        """
        Отримати список назв УСІХ товарів на сторінці.
        Повертає: ["Sauce Labs Backpack", "Sauce Labs Bike Light", ...]
        """
        elements = self.driver.find_elements(*self.PRODUCT_NAMES)  # Знаходимо всі елементи з назвами
        return [el.text for el in elements]                        # Витягуємо текст з кожного елемента

    def get_all_product_prices(self):
        """
        Отримати список цін УСІХ товарів як числа (float).
        Ціни на сайті у форматі "$29.99" — видаляємо "$" і конвертуємо у число.
        Повертає: [29.99, 9.99, 15.99, ...]
        """
        elements = self.driver.find_elements(*self.PRODUCT_PRICES)          # Знаходимо всі елементи з цінами
        return [float(el.text.replace("$", "")) for el in elements]         # Прибираємо "$" і конвертуємо у float

    def get_product_count(self):
        """Отримати кількість товарів на сторінці (очікується 6)."""
        return len(self.driver.find_elements(*self.PRODUCT_ITEMS))  # Рахуємо кількість карток товарів

    # ==================== МЕТОДИ СОРТУВАННЯ ====================

    def sort_by(self, option):
        """
        Сортувати товари за обраним критерієм.
        Параметр option — значення value у випадаючому списку:
          'az'   — за назвою A→Z (за алфавітом)
          'za'   — за назвою Z→A (зворотній алфавіт)
          'lohi' — за ціною від низької до високої
          'hilo' — за ціною від високої до низької
        """
        dropdown = Select(self.driver.find_element(*self.SORT_DROPDOWN))  # Створюємо об'єкт Select для dropdown
        dropdown.select_by_value(option)                                  # Обираємо опцію за значенням value
        return self

    # ==================== МЕТОДИ КОШИКА ====================

    def add_product_to_cart(self, index=0):
        """
        Додати товар у кошик за його індексом (порядковим номером).
        index=0 — перший товар, index=1 — другий, і т.д.
        """
        buttons = self.driver.find_elements(*self.ADD_TO_CART_BUTTONS)  # Знаходимо всі кнопки "Add to cart"
        if index < len(buttons):                                        # Перевіряємо чи індекс валідний
            buttons[index].click()                                      # Клікаємо по потрібній кнопці
        return self

    def get_cart_count(self):
        """
        Отримати кількість товарів у кошику (число на іконці кошика).
        Якщо кошик порожній — значок відсутній, повертаємо 0.
        """
        try:
            badge = self.driver.find_element(*self.CART_BADGE)  # Шукаємо значок з числом
            return int(badge.text)                              # Конвертуємо текст у число
        except:
            return 0                                            # Значок не знайдено — кошик порожній

    def remove_product_from_cart(self, index=0):
        """
        Видалити товар з кошика за індексом.
        Після додавання товару кнопка "Add to cart" змінюється на "Remove".
        """
        buttons = self.driver.find_elements(*self.REMOVE_BUTTONS)  # Знаходимо всі кнопки "Remove"
        if index < len(buttons):                                    # Перевіряємо чи індекс валідний
            buttons[index].click()                                  # Клікаємо "Remove"
        return self

    # ==================== МЕТОДИ ПОШУКУ ТА ФІЛЬТРАЦІЇ ====================

    def click_product_by_name(self, name):
        """Натиснути на товар за його точною назвою для перегляду деталей."""
        elements = self.driver.find_elements(*self.PRODUCT_NAMES)  # Знаходимо всі назви товарів
        for el in elements:                                         # Проходимо по кожному
            if el.text == name:                                     # Якщо назва збігається
                el.click()                                          # Клікаємо по ній
                break                                               # Зупиняємо пошук
        return self

    def find_products_by_partial_name(self, partial_name):
        """
        Знайти товари за частковою назвою (пошук підрядка).
        Наприклад: "Sauce Labs" знайде всі товари з цим текстом у назві.
        Пошук нечутливий до регістру (lower()).
        Повертає список назв знайдених товарів.
        """
        all_names = self.get_all_product_names()                                    # Отримуємо всі назви
        return [name for name in all_names if partial_name.lower() in name.lower()]  # Фільтруємо за підрядком

    def filter_products_by_price_range(self, min_price, max_price):
        """
        Фільтрувати товари за діапазоном цін.
        Повертає список словників: [{"name": "...", "price": 29.99}, ...]
        Включає тільки товари з ціною від min_price до max_price (включно).
        """
        names = self.get_all_product_names()     # Отримуємо всі назви
        prices = self.get_all_product_prices()   # Отримуємо всі ціни
        result = []                              # Порожній список для результатів
        for name, price in zip(names, prices):   # Проходимо по парах (назва, ціна) одночасно
            if min_price <= price <= max_price:   # Якщо ціна в діапазоні
                result.append({"name": name, "price": price})  # Додаємо у результат
        return result
