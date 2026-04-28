"""
=============================================================================
ФАЙЛ: pages/registration_page.py
ПРИЗНАЧЕННЯ: Page Object Model (POM) для форми реєстрації студента.
             Описує всі поля форми та дії для їх заповнення.
САЙТ: https://demoqa.com/automation-practice-form
ВИКОРИСТОВУЄТЬСЯ У: tests/test_02_registration.py (Завдання 2)
=============================================================================
Форма містить поля: ім'я, прізвище, email, стать, телефон,
дата народження, предмети, хобі, адреса та кнопку Submit.
Після успішної відправки з'являється модальне вікно з результатами.
=============================================================================
"""

# --- Імпорт бібліотек ---
from selenium.webdriver.common.by import By              # Способи пошуку елементів на сторінці
from selenium.webdriver.common.keys import Keys          # Клавіші клавіатури (Enter, Tab тощо)
from selenium.webdriver.support.ui import WebDriverWait  # Явне очікування
from selenium.webdriver.support import expected_conditions as EC  # Умови очікування
import time                                              # Затримки (паузи) між діями


class RegistrationPage:
    """
    POM-клас для форми реєстрації студента на DemoQA.
    Містить локатори всіх полів форми та методи для їх заповнення.
    """

    # URL сторінки з формою реєстрації
    URL = "https://demoqa.com/automation-practice-form"

    # ==================== ЛОКАТОРИ ЕЛЕМЕНТІВ ФОРМИ ====================
    # Основні поля введення (пошук за ID)
    FIRST_NAME = (By.ID, "firstName")          # Поле "Ім'я"
    LAST_NAME = (By.ID, "lastName")            # Поле "Прізвище"
    EMAIL = (By.ID, "userEmail")               # Поле "Email"
    MOBILE = (By.ID, "userNumber")             # Поле "Номер телефону"
    DATE_OF_BIRTH = (By.ID, "dateOfBirthInput")  # Поле "Дата народження"
    SUBJECTS_INPUT = (By.ID, "subjectsInput")  # Поле "Предмети" (з автодоповненням)
    CURRENT_ADDRESS = (By.ID, "currentAddress")  # Поле "Адреса"
    SUBMIT_BUTTON = (By.ID, "submit")          # Кнопка "Submit"

    # Радіо-кнопки вибору статі (пошук за CSS-селектором label)
    # Клікаємо по label, а не по input, бо input прихований під стилями
    GENDER_MALE = (By.CSS_SELECTOR, "label[for='gender-radio-1']")    # Стать: Чоловіча
    GENDER_FEMALE = (By.CSS_SELECTOR, "label[for='gender-radio-2']")  # Стать: Жіноча
    GENDER_OTHER = (By.CSS_SELECTOR, "label[for='gender-radio-3']")   # Стать: Інша

    # Чекбокси вибору хобі
    HOBBY_SPORTS = (By.CSS_SELECTOR, "label[for='hobbies-checkbox-1']")   # Хобі: Спорт
    HOBBY_READING = (By.CSS_SELECTOR, "label[for='hobbies-checkbox-2']")  # Хобі: Читання
    HOBBY_MUSIC = (By.CSS_SELECTOR, "label[for='hobbies-checkbox-3']")    # Хобі: Музика

    # Елементи модального вікна з результатами (з'являється після Submit)
    MODAL_TITLE = (By.ID, "example-modal-sizes-title-lg")               # Заголовок модального вікна
    MODAL_TABLE = (By.CSS_SELECTOR, ".table-responsive table tbody")    # Таблиця з даними у модальному вікні
    CLOSE_MODAL = (By.ID, "closeLargeModal")                            # Кнопка закриття модального вікна

    # Локатори для перевірки валідації (невалідні поля)
    FIRST_NAME_VALIDATION = (By.CSS_SELECTOR, "#firstName:invalid")  # Ім'я не пройшло валідацію
    LAST_NAME_VALIDATION = (By.CSS_SELECTOR, "#lastName:invalid")    # Прізвище не пройшло валідацію
    MOBILE_VALIDATION = (By.CSS_SELECTOR, "#userNumber:invalid")     # Телефон не пройшов валідацію

    def __init__(self, driver):
        """Конструктор: зберігає посилання на браузер."""
        self.driver = driver

    def open(self):
        """
        Відкрити сторінку форми реєстрації.
        Також видаляє рекламні банери та футер, які можуть перекривати кнопки.
        """
        self.driver.get(self.URL)  # Переходимо на сторінку

        # Видаляємо рекламу через JavaScript, щоб вона не заважала клікати по елементах
        try:
            self.driver.execute_script("""
                var ads = document.querySelectorAll('#adplus-anchor, #fixedban, .ad, footer');
                ads.forEach(function(ad) { ad.remove(); });
            """)
        except:
            pass  # Якщо реклами немає — просто ігноруємо помилку
        return self

    def enter_first_name(self, name):
        """Ввести ім'я у відповідне поле."""
        field = self.driver.find_element(*self.FIRST_NAME)  # Знаходимо поле "Ім'я"
        field.clear()                                       # Очищаємо
        field.send_keys(name)                               # Вводимо текст
        return self

    def enter_last_name(self, name):
        """Ввести прізвище у відповідне поле."""
        field = self.driver.find_element(*self.LAST_NAME)   # Знаходимо поле "Прізвище"
        field.clear()                                       # Очищаємо
        field.send_keys(name)                               # Вводимо текст
        return self

    def enter_email(self, email):
        """Ввести email у відповідне поле."""
        field = self.driver.find_element(*self.EMAIL)       # Знаходимо поле "Email"
        field.clear()                                       # Очищаємо
        field.send_keys(email)                              # Вводимо email
        return self

    def select_gender(self, gender="Male"):
        """
        Обрати стать: Male (Чоловіча), Female (Жіноча), Other (Інша).
        Використовує JavaScript для кліку, бо стандартний click() не працює
        через приховані radio-кнопки на цьому сайті.
        """
        # Словник: назва статі → відповідний локатор
        genders = {
            "Male": self.GENDER_MALE,
            "Female": self.GENDER_FEMALE,
            "Other": self.GENDER_OTHER
        }
        element = self.driver.find_element(*genders[gender])  # Знаходимо потрібний label

        # Прокручуємо сторінку до елемента (щоб він був видимий)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)

        # Клікаємо через JavaScript (обхід проблеми з перекриттям елементів)
        self.driver.execute_script("arguments[0].click();", element)
        return self

    def enter_mobile(self, mobile):
        """Ввести номер телефону (10 цифр)."""
        field = self.driver.find_element(*self.MOBILE)      # Знаходимо поле "Телефон"
        field.clear()                                       # Очищаємо
        field.send_keys(mobile)                             # Вводимо номер
        return self

    def enter_subject(self, subject):
        """
        Ввести предмет у поле з автодоповненням.
        Після введення тексту натискаємо Enter для підтвердження вибору.
        """
        field = self.driver.find_element(*self.SUBJECTS_INPUT)  # Знаходимо поле "Предмети"
        field.send_keys(subject)                                # Вводимо назву предмету
        time.sleep(0.5)                                         # Чекаємо 0.5 сек поки з'явиться список
        field.send_keys(Keys.ENTER)                             # Натискаємо Enter для вибору
        return self

    def select_hobby(self, hobby="Sports"):
        """
        Обрати хобі: Sports (Спорт), Reading (Читання), Music (Музика).
        Аналогічно до статі — використовує JavaScript для кліку.
        """
        # Словник: назва хобі → відповідний локатор
        hobbies = {
            "Sports": self.HOBBY_SPORTS,
            "Reading": self.HOBBY_READING,
            "Music": self.HOBBY_MUSIC
        }
        element = self.driver.find_element(*hobbies[hobby])  # Знаходимо потрібний чекбокс

        # Прокручуємо до елемента і клікаємо через JavaScript
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        self.driver.execute_script("arguments[0].click();", element)
        return self

    def enter_address(self, address):
        """Ввести адресу у текстове поле."""
        field = self.driver.find_element(*self.CURRENT_ADDRESS)  # Знаходимо поле "Адреса"
        field.clear()                                            # Очищаємо
        field.send_keys(address)                                 # Вводимо адресу
        return self

    def click_submit(self):
        """Натиснути кнопку Submit для відправки форми."""
        button = self.driver.find_element(*self.SUBMIT_BUTTON)  # Знаходимо кнопку Submit
        # Клікаємо через JavaScript (кнопка може бути перекрита футером)
        self.driver.execute_script("arguments[0].click();", button)
        return self

    def fill_full_form(self, first_name, last_name, email, gender, mobile,
                       subject=None, hobby=None, address=None):
        """
        Заповнити всю форму одним методом (зручний комбінований метод).
        Обов'язкові параметри: first_name, last_name, email, gender, mobile.
        Необов'язкові: subject, hobby, address (заповнюються тільки якщо передані).
        """
        self.enter_first_name(first_name)   # Заповнюємо ім'я
        self.enter_last_name(last_name)     # Заповнюємо прізвище
        self.enter_email(email)             # Заповнюємо email
        self.select_gender(gender)          # Обираємо стать
        self.enter_mobile(mobile)           # Вводимо телефон
        if subject:                         # Якщо передано предмет — заповнюємо
            self.enter_subject(subject)
        if hobby:                           # Якщо передано хобі — обираємо
            self.select_hobby(hobby)
        if address:                         # Якщо передано адресу — вводимо
            self.enter_address(address)
        return self

    def is_modal_visible(self):
        """
        Перевірити чи з'явилось модальне вікно з результатами після Submit.
        Повертає True якщо вікно видиме, False якщо ні.
        """
        try:
            wait = WebDriverWait(self.driver, 5)                                    # Чекаємо до 5 секунд
            wait.until(EC.visibility_of_element_located(self.MODAL_TITLE))          # Шукаємо заголовок вікна
            return True                                                             # Знайдено — форма відправлена
        except:
            return False                                                            # Не знайдено — форма не відправлена

    def get_modal_title(self):
        """Отримати текст заголовку модального вікна (наприклад, 'Thanks for submitting the form')."""
        wait = WebDriverWait(self.driver, 5)
        element = wait.until(EC.visibility_of_element_located(self.MODAL_TITLE))
        return element.text  # Повертаємо текст заголовку

    def get_modal_data(self):
        """
        Отримати дані з таблиці модального вікна як словник.
        Наприклад: {"Student Name": "Іван Петренко", "Student Email": "ivan@example.com", ...}
        """
        wait = WebDriverWait(self.driver, 5)
        table = wait.until(EC.visibility_of_element_located(self.MODAL_TABLE))  # Знаходимо таблицю
        rows = table.find_elements(By.TAG_NAME, "tr")                           # Отримуємо всі рядки таблиці
        data = {}                                                               # Порожній словник для результатів
        for row in rows:                                                        # Проходимо по кожному рядку
            cells = row.find_elements(By.TAG_NAME, "td")                        # Отримуємо комірки рядка
            if len(cells) == 2:                                                 # Якщо є 2 комірки (ключ + значення)
                data[cells[0].text] = cells[1].text                             # Додаємо у словник
        return data

    def is_form_invalid(self):
        """
        Перевірити чи форма не пройшла валідацію (поля підсвічені червоним).
        Клас 'was-validated' додається до форми після невдалої спроби відправки.
        """
        try:
            self.driver.find_element(By.CSS_SELECTOR, "form.was-validated")  # Шукаємо форму з класом валідації
            return True                                                      # Знайдено — форма невалідна
        except:
            return False                                                     # Не знайдено — форма валідна
