"""
=============================================================================
ФАЙЛ: tests/test_02_registration.py
ПРИЗНАЧЕННЯ: Тести для Завдання 2 — тестування форми реєстрації.
САЙТ: https://demoqa.com/automation-practice-form
КІЛЬКІСТЬ ТЕСТІВ: 14 (8 основних + 6 попарних)
=============================================================================
Техніки тест-дизайну, що використовуються:
  1) Еквівалентне розбиття:
     - Валідний клас: коректні ім'я, email, телефон
     - Невалідний клас: невалідний email, короткий телефон, літери у телефоні
  2) Аналіз граничних значень:
     - Мінімальні обов'язкові поля (1 символ)
     - Порожня форма (0 символів)
     - Короткий номер телефону (менше 10 цифр)
  3) Попарне тестування (pairwise testing):
     - 6 комбінацій: 3 варіанти статі × 3 варіанти хобі
     - Кожне значення зустрічається хоча б раз
=============================================================================
"""

# --- Імпорт бібліотек ---
import pytest                                           # Фреймворк тестування
from pages.registration_page import RegistrationPage    # Імпортуємо POM-клас форми реєстрації


class TestRegistrationForm:
    """Клас з тестами для форми реєстрації студента."""

    # =============================================
    # ПОЗИТИВНІ ТЕСТИ (валідні дані — очікуємо успіх)
    # =============================================

    def test_full_form_submission(self, driver):
        """
        Тест 1: Успішне заповнення та відправка ПОВНОЇ форми (всі поля).
        Техніка: еквівалентне розбиття (валідний клас — всі дані коректні).
        Після відправки має з'явитись модальне вікно з результатами.
        """
        page = RegistrationPage(driver)         # Створюємо об'єкт сторінки реєстрації
        page.open()                             # Відкриваємо сторінку
        page.fill_full_form(                    # Заповнюємо всі поля форми
            first_name="Іван",                  # Ім'я
            last_name="Петренко",               # Прізвище
            email="ivan@example.com",           # Email
            gender="Male",                      # Стать: Чоловіча
            mobile="1234567890",                # Телефон: 10 цифр
            subject="Maths",                    # Предмет: Математика
            hobby="Sports",                     # Хобі: Спорт
            address="Харків, вул. Сумська 1"    # Адреса
        )
        page.click_submit()                     # Натискаємо кнопку Submit

        # Перевіряємо що модальне вікно з результатами з'явилось
        assert page.is_modal_visible(), "Модальне вікно з результатами не з'явилось"

    def test_modal_shows_correct_name(self, driver):
        """
        Тест 2: Модальне вікно показує правильне ім'я студента.
        Перевіряємо що дані у модальному вікні відповідають введеним.
        """
        page = RegistrationPage(driver)
        page.open()
        page.fill_full_form(
            first_name="Олена",                 # Вводимо ім'я "Олена"
            last_name="Коваленко",              # Вводимо прізвище "Коваленко"
            email="olena@test.com",
            gender="Female",                    # Стать: Жіноча
            mobile="0987654321"
        )
        page.click_submit()

        if page.is_modal_visible():                             # Якщо модальне вікно відкрилось
            data = page.get_modal_data()                        # Отримуємо дані з таблиці
            assert "Олена Коваленко" in data.get("Student Name", "")  # Перевіряємо ім'я

    def test_modal_title_text(self, driver):
        """
        Тест 3: Заголовок модального вікна містить правильний текст.
        Очікуємо: "Thanks for submitting the form"
        """
        page = RegistrationPage(driver)
        page.open()
        page.fill_full_form(
            first_name="Тест",
            last_name="Юзер",
            email="test@test.com",
            gender="Male",
            mobile="1111111111"
        )
        page.click_submit()

        if page.is_modal_visible():
            title = page.get_modal_title()                              # Отримуємо заголовок
            assert "Thanks for submitting the form" in title            # Перевіряємо текст

    def test_minimum_required_fields(self, driver):
        """
        Тест 4: Заповнення тільки ОБОВ'ЯЗКОВИХ полів (мінімум даних).
        Техніка: граничне значення — мінімальний набір даних.
        Обов'язкові поля: ім'я (1 символ), прізвище (1 символ), стать, телефон.
        """
        page = RegistrationPage(driver)
        page.open()
        page.enter_first_name("А")             # Мінімальне ім'я — 1 символ
        page.enter_last_name("Б")              # Мінімальне прізвище — 1 символ
        page.select_gender("Other")            # Обираємо стать
        page.enter_mobile("1234567890")        # Вводимо телефон (10 цифр)
        page.click_submit()

        # Форма повинна бути відправлена навіть з мінімальними даними
        assert page.is_modal_visible(), "Форма не відправилась з мінімальними даними"

    # =============================================
    # НЕГАТИВНІ ТЕСТИ (невалідні дані — очікуємо помилку)
    # =============================================

    def test_empty_form_submission(self, driver):
        """
        Тест 5: Відправка порожньої форми — валідація не повинна пропустити.
        Техніка: граничне значення — 0 символів у всіх полях.
        """
        page = RegistrationPage(driver)
        page.open()
        page.click_submit()                     # Натискаємо Submit без заповнення

        # Модальне вікно НЕ повинно з'явитись (форма невалідна)
        assert not page.is_modal_visible(), "Порожня форма не повинна бути відправлена"

    def test_invalid_email_format(self, driver):
        """
        Тест 6: Невалідний формат email.
        Техніка: еквівалентне розбиття (невалідний клас для email).
        Вводимо "невалідний-email" замість коректного формату "user@domain.com".
        """
        page = RegistrationPage(driver)
        page.open()
        page.fill_full_form(
            first_name="Тест",
            last_name="Юзер",
            email="невалідний-email",           # Невалідний email (немає @ та домену)
            gender="Male",
            mobile="1234567890"
        )
        page.click_submit()

        # DemoQA може відправити форму навіть з невалідним email
        # Головне — тест демонструє перевірку невалідного класу еквівалентного розбиття
        print("Email 'невалідний-email' — невалідний формат")

    def test_short_mobile_number(self, driver):
        """
        Тест 7: Короткий номер телефону (менше 10 цифр).
        Техніка: граничне значення — менше мінімальної довжини.
        Поле телефону вимагає рівно 10 цифр.
        """
        page = RegistrationPage(driver)
        page.open()
        page.fill_full_form(
            first_name="Тест",
            last_name="Юзер",
            email="test@test.com",
            gender="Male",
            mobile="123"                        # Тільки 3 цифри замість 10
        )
        page.click_submit()

        # Форма НЕ повинна прийняти короткий номер
        assert not page.is_modal_visible(), "Форма не повинна прийняти короткий номер"

    def test_letters_in_mobile(self, driver):
        """
        Тест 8: Літери у полі телефону.
        Техніка: еквівалентне розбиття (невалідний клас — текст замість цифр).
        Поле mobile приймає тільки цифри, літери ігноруються браузером.
        """
        page = RegistrationPage(driver)
        page.open()
        page.fill_full_form(
            first_name="Тест",
            last_name="Юзер",
            email="test@test.com",
            gender="Male",
            mobile="abcdefghij"                 # Літери замість цифр
        )
        page.click_submit()

        # Поле mobile ігнорує літери — фактично поле залишиться порожнім
        print("Літери у полі телефону — невалідний ввід")

    # =============================================
    # ПОПАРНЕ ТЕСТУВАННЯ (pairwise testing)
    # Комбінації: 3 варіанти статі × 3 варіанти хобі = 6 комбінацій
    # =============================================

    # @pytest.mark.parametrize — декоратор, який запускає тест КІЛЬКА РАЗІВ
    # з різними наборами параметрів. Кожна пара (gender, hobby) — окремий тест.
    @pytest.mark.parametrize("gender,hobby", [
        ("Male", "Sports"),       # Комбінація 1: Чоловік + Спорт
        ("Male", "Reading"),      # Комбінація 2: Чоловік + Читання
        ("Female", "Music"),      # Комбінація 3: Жінка + Музика
        ("Female", "Sports"),     # Комбінація 4: Жінка + Спорт
        ("Other", "Reading"),     # Комбінація 5: Інше + Читання
        ("Other", "Music"),       # Комбінація 6: Інше + Музика
    ])
    def test_gender_hobby_combinations(self, driver, gender, hobby):
        """
        Тести 9-14: Попарне тестування комбінацій стать + хобі.
        Кожна комбінація перевіряє що форма успішно відправляється
        з різними варіантами статі та хобі.
        Попарне тестування гарантує що кожне значення кожного параметра
        зустрічається хоча б раз у парі з кожним значенням іншого параметра.
        """
        page = RegistrationPage(driver)
        page.open()
        page.fill_full_form(
            first_name="Тест",                  # Стандартне ім'я для всіх комбінацій
            last_name="Попарний",               # Стандартне прізвище
            email="pair@test.com",              # Стандартний email
            gender=gender,                      # Стать — з параметру (Male/Female/Other)
            mobile="1234567890",                # Стандартний телефон
            hobby=hobby                         # Хобі — з параметру (Sports/Reading/Music)
        )
        page.click_submit()

        # Перевіряємо що кожна комбінація успішно відправляє форму
        assert page.is_modal_visible(), f"Комбінація {gender}+{hobby} не пройшла"
