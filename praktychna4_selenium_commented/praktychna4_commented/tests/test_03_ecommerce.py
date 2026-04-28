"""
=============================================================================
ФАЙЛ: tests/test_03_ecommerce.py
ПРИЗНАЧЕННЯ: Тести для Завдання 3 — тестування пошуку та фільтрації
             на e-commerce (інтернет-магазин) сайті.
САЙТ: https://www.saucedemo.com (тестовий інтернет-магазин)
КІЛЬКІСТЬ ТЕСТІВ: 22
=============================================================================
Логін для сайту: standard_user / secret_sauce
На сайті 6 товарів з різними назвами та цінами.

Техніки тест-дизайну, що використовуються:
  1) Еквівалентне розбиття:
     - Валідний клас: пошук існуючого товару
     - Невалідний клас: пошук неіснуючого товару
  2) Аналіз граничних значень:
     - Фільтрація за ціною: діапазон з товарами, діапазон без товарів ($0-$1)
     - Перевірка що всі ціни > 0
  3) Попарне тестування:
     - 4 варіанти сортування (az, za, lohi, hilo)
=============================================================================
"""

# --- Імпорт бібліотек ---
import pytest                                                       # Фреймворк тестування
from pages.search_page import SauceDemoLoginPage, ProductsPage      # Імпортуємо POM-класи магазину


class TestEcommerceSearch:
    """Клас з тестами для пошуку та фільтрації товарів в інтернет-магазині."""

    def _login(self, driver):
        """
        Допоміжний метод: логін на сайт перед кожним тестом.
        Повертає об'єкт ProductsPage для роботи з товарами.
        Метод починається з _ (підкреслення) — це конвенція Python для приватних методів.
        """
        login_page = SauceDemoLoginPage(driver)     # Створюємо об'єкт сторінки логіну
        login_page.open()                           # Відкриваємо сторінку
        login_page.login()                          # Логінимось (стандартні дані за замовчуванням)
        return ProductsPage(driver)                 # Повертаємо сторінку товарів

    # =============================================
    # ТЕСТИ ВІДОБРАЖЕННЯ ТОВАРІВ (базові перевірки)
    # =============================================

    def test_products_page_loads(self, driver):
        """
        Тест 1: Сторінка товарів завантажується після логіну.
        Перевіряємо що заголовок сторінки = "Products".
        """
        products = self._login(driver)                          # Логінимось і отримуємо сторінку товарів
        assert products.get_page_title() == "Products"          # Перевіряємо заголовок

    def test_products_count(self, driver):
        """
        Тест 2: На сторінці відображається рівно 6 товарів.
        Техніка: граничне значення — точна кількість.
        """
        products = self._login(driver)
        assert products.get_product_count() == 6                # Має бути рівно 6 товарів

    def test_all_products_have_names(self, driver):
        """
        Тест 3: Усі товари мають назви (жоден не порожній).
        """
        products = self._login(driver)
        names = products.get_all_product_names()                # Отримуємо список назв
        assert len(names) == 6                                  # Має бути 6 назв
        for name in names:                                      # Перевіряємо кожну назву
            assert len(name) > 0, "Знайдено товар без назви"    # Назва не порожня

    def test_all_products_have_prices(self, driver):
        """
        Тест 4: Усі товари мають ціни більше 0.
        Техніка: граничне значення — ціна > 0 (нижня межа).
        """
        products = self._login(driver)
        prices = products.get_all_product_prices()              # Отримуємо список цін
        assert len(prices) == 6                                 # Має бути 6 цін
        for price in prices:                                    # Перевіряємо кожну ціну
            assert price > 0, f"Знайдено товар з ціною {price}" # Ціна має бути додатньою

    # =============================================
    # ТЕСТИ ПОШУКУ ЗА НАЗВОЮ (фільтрація по тексту)
    # =============================================

    def test_search_by_full_name(self, driver):
        """
        Тест 5: Пошук товару за ПОВНОЮ назвою.
        Техніка: еквівалентне розбиття (валідний клас — точна назва).
        """
        products = self._login(driver)
        found = products.find_products_by_partial_name("Sauce Labs Backpack")  # Шукаємо за повною назвою
        assert len(found) == 1                                                  # Має знайти рівно 1 товар
        assert found[0] == "Sauce Labs Backpack"                                # Перевіряємо назву

    def test_search_by_partial_name(self, driver):
        """
        Тест 6: Пошук товарів за ЧАСТКОВОЮ назвою 'Sauce Labs'.
        5 з 6 товарів містять "Sauce Labs" у назві.
        """
        products = self._login(driver)
        found = products.find_products_by_partial_name("Sauce Labs")            # Шукаємо за частиною назви
        assert len(found) == 5, "П'ять товарів мають містити 'Sauce Labs' у назві"

    def test_search_nonexistent_product(self, driver):
        """
        Тест 7: Пошук НЕІСНУЮЧОГО товару.
        Техніка: еквівалентне розбиття (невалідний клас — товар не існує).
        """
        products = self._login(driver)
        found = products.find_products_by_partial_name("iPhone 15")             # Шукаємо неіснуючий товар
        assert len(found) == 0, "Неіснуючий товар не повинен бути знайдений"    # Результат порожній

    def test_search_case_insensitive(self, driver):
        """
        Тест 8: Пошук нечутливий до регістру (великі/малі літери).
        "backpack" має знайти "Sauce Labs Backpack".
        """
        products = self._login(driver)
        found = products.find_products_by_partial_name("backpack")              # Шукаємо малими літерами
        assert len(found) >= 1, "Пошук повинен знаходити незалежно від регістру"

    # =============================================
    # ТЕСТИ ФІЛЬТРАЦІЇ ЗА ЦІНОЮ
    # =============================================

    def test_filter_by_price_range(self, driver):
        """
        Тест 9: Фільтрація товарів за діапазоном цін $7-$16.
        Техніка: еквівалентне розбиття (валідний діапазон з товарами).
        """
        products = self._login(driver)
        filtered = products.filter_products_by_price_range(7.0, 16.0)           # Фільтруємо за ціною
        assert len(filtered) > 0, "Повинні бути товари у діапазоні $7-$16"      # Має знайти хоча б 1
        for item in filtered:                                                    # Перевіряємо кожен знайдений
            assert 7.0 <= item["price"] <= 16.0                                  # Ціна в діапазоні

    def test_filter_by_high_price(self, driver):
        """
        Тест 10: Фільтрація дорогих товарів (ціна > $30).
        """
        products = self._login(driver)
        filtered = products.filter_products_by_price_range(30.0, 100.0)         # Фільтруємо дорогі
        for item in filtered:
            assert item["price"] >= 30.0                                         # Кожен товар >= $30

    def test_filter_no_results(self, driver):
        """
        Тест 11: Фільтрація з діапазоном БЕЗ товарів ($0-$1).
        Техніка: граничне значення — діапазон де немає жодного товару.
        Найдешевший товар коштує ~$7.99, тому в діапазоні $0-$1 нічого немає.
        """
        products = self._login(driver)
        filtered = products.filter_products_by_price_range(0.0, 1.0)            # Діапазон без товарів
        assert len(filtered) == 0, "Не повинно бути товарів дешевше $1"

    # =============================================
    # ТЕСТИ СОРТУВАННЯ
    # =============================================

    def test_sort_az(self, driver):
        """
        Тест 12: Сортування за назвою A→Z (за алфавітом).
        Перевіряємо що назви йдуть в алфавітному порядку.
        """
        products = self._login(driver)
        products.sort_by("az")                                                  # Сортуємо A→Z
        names = products.get_all_product_names()                                # Отримуємо назви
        assert names == sorted(names), "Товари не відсортовані A-Z"             # Порівнюємо з sorted()

    def test_sort_za(self, driver):
        """
        Тест 13: Сортування за назвою Z→A (зворотній алфавіт).
        """
        products = self._login(driver)
        products.sort_by("za")                                                  # Сортуємо Z→A
        names = products.get_all_product_names()
        assert names == sorted(names, reverse=True), "Товари не відсортовані Z-A"  # reverse=True — зворотній порядок

    def test_sort_price_low_to_high(self, driver):
        """
        Тест 14: Сортування за ціною від НИЗЬКОЇ до ВИСОКОЇ.
        Перевіряємо що ціни йдуть за зростанням.
        """
        products = self._login(driver)
        products.sort_by("lohi")                                                # Сортуємо ціна↑
        prices = products.get_all_product_prices()
        assert prices == sorted(prices), "Ціни не відсортовані за зростанням"

    def test_sort_price_high_to_low(self, driver):
        """
        Тест 15: Сортування за ціною від ВИСОКОЇ до НИЗЬКОЇ.
        Перевіряємо що ціни йдуть за спаданням.
        """
        products = self._login(driver)
        products.sort_by("hilo")                                                # Сортуємо ціна↓
        prices = products.get_all_product_prices()
        assert prices == sorted(prices, reverse=True), "Ціни не відсортовані за спаданням"

    # =============================================
    # ТЕСТИ КОШИКА (додавання/видалення товарів)
    # =============================================

    def test_add_to_cart(self, driver):
        """
        Тест 16: Додавання ОДНОГО товару в кошик.
        Після додавання на іконці кошика має з'явитись число "1".
        """
        products = self._login(driver)
        products.add_product_to_cart(0)                                         # Додаємо перший товар (індекс 0)
        assert products.get_cart_count() == 1                                   # У кошику 1 товар

    def test_add_multiple_to_cart(self, driver):
        """
        Тест 17: Додавання КІЛЬКОХ товарів у кошик.
        Додаємо 3 товари — на іконці має бути "3".
        """
        products = self._login(driver)
        products.add_product_to_cart(0)                                         # Додаємо 1-й товар
        products.add_product_to_cart(1)                                         # Додаємо 2-й товар
        products.add_product_to_cart(2)                                         # Додаємо 3-й товар
        assert products.get_cart_count() == 3                                   # У кошику 3 товари

    def test_remove_from_cart(self, driver):
        """
        Тест 18: Видалення товару з кошика.
        Додаємо товар → перевіряємо що він є → видаляємо → перевіряємо що кошик порожній.
        """
        products = self._login(driver)
        products.add_product_to_cart(0)                                         # Додаємо товар
        assert products.get_cart_count() == 1                                   # Перевіряємо: 1 товар
        products.remove_product_from_cart(0)                                    # Видаляємо товар
        assert products.get_cart_count() == 0                                   # Перевіряємо: кошик порожній

    # =============================================
    # ПОПАРНЕ ТЕСТУВАННЯ (pairwise — комбінації сортування)
    # =============================================

    # @pytest.mark.parametrize запускає тест 4 рази з різними параметрами
    # Кожна пара (sort_option, check) — окремий тест
    @pytest.mark.parametrize("sort_option,check", [
        ("az", "names_asc"),        # Комбінація 1: сортування A→Z, перевірка назв за зростанням
        ("za", "names_desc"),       # Комбінація 2: сортування Z→A, перевірка назв за спаданням
        ("lohi", "prices_asc"),     # Комбінація 3: сортування ціна↑, перевірка цін за зростанням
        ("hilo", "prices_desc"),    # Комбінація 4: сортування ціна↓, перевірка цін за спаданням
    ])
    def test_sort_combinations(self, driver, sort_option, check):
        """
        Тести 19-22: Попарне тестування різних варіантів сортування.
        Перевіряємо що кожен варіант сортування працює правильно.
        Це демонструє техніку попарного тестування — перебір всіх варіантів.
        """
        products = self._login(driver)
        products.sort_by(sort_option)                                           # Застосовуємо сортування

        # Перевіряємо результат залежно від типу сортування
        if check == "names_asc":                                                # A→Z: назви за алфавітом
            names = products.get_all_product_names()
            assert names == sorted(names)
        elif check == "names_desc":                                             # Z→A: назви у зворотньому порядку
            names = products.get_all_product_names()
            assert names == sorted(names, reverse=True)
        elif check == "prices_asc":                                             # Ціна↑: від дешевих до дорогих
            prices = products.get_all_product_prices()
            assert prices == sorted(prices)
        elif check == "prices_desc":                                            # Ціна↓: від дорогих до дешевих
            prices = products.get_all_product_prices()
            assert prices == sorted(prices, reverse=True)
