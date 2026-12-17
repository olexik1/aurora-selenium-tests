import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "https://avrora.ua/"


@pytest.fixture(scope="module")
def driver():
    options = webdriver.ChromeOptions()
    options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(0)
    yield browser


def find_first(driver, locators, timeout=15):
    """Чекає перший видимий елемент серед усіх локаторів одночасно."""
    def _locate(d):
        for by, value in locators:
            elements = d.find_elements(by, value)
            for el in elements:
                try:
                    if el.is_displayed():
                        return el
                except Exception:
                    continue
        return False

    try:
        return WebDriverWait(driver, timeout, poll_frequency=0.3).until(_locate)
    except Exception:
        raise AssertionError(
            f"Не знайдено жоден із елементів за {timeout}с: {locators} (URL: {driver.current_url})"
        )


def safe_click(driver, element):
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    time.sleep(0.3)
    try:
        element.click()
    except Exception:
        driver.execute_script("arguments[0].click();", element)


def search_query(driver, text, submit=True):
    search_input = find_first(
        driver,
        [
            (By.ID, "search_input"),
            (By.CSS_SELECTOR, "input[type='search']"),
            (By.CSS_SELECTOR, "input[placeholder*='Пошук']"),
        ],
        timeout=15,
    )
    safe_click(driver, search_input)
    search_input.clear()
    search_input.send_keys(text)

    if submit:
        time.sleep(0.5)
        search_input.send_keys(Keys.ENTER)
        # Якщо форма не відправилась по Enter — клікаємо кнопку пошуку
        time.sleep(1)
        submit_btns = driver.find_elements(
            By.CSS_SELECTOR, "form button[type='submit'], .ty-search-magnifier"
        )
        for btn in submit_btns:
            if btn.is_displayed():
                try:
                    btn.click()
                except Exception:
                    pass
                break


def open_first_product(driver):
    """Знаходить і відкриває перший товар на сторінці пошуку або каталогу."""
    product_link = find_first(
        driver,
        [
            (By.CSS_SELECTOR, "a.product-title"),
            (By.CSS_SELECTOR, ".ut2-gl__name a"),
            (By.CSS_SELECTOR, "a.ty-grid-list__item-name"),
            (By.CSS_SELECTOR, ".ty-grid-list__image a"),
            (By.CSS_SELECTOR, "[class*='product'] a[href^='https://avrora.ua/']"),
            (By.CSS_SELECTOR, ".gallery-products__items"),
            (By.CSS_SELECTOR, ".ss__sug-item"),
        ],
        timeout=15,
    )
    safe_click(driver, product_link)


def test_01_search_and_cart_e2e(driver):
    """TC_AUTO_01: Пошук товару 'чашка' -> відкриття картки -> додавання в кошик."""
    driver.get(BASE_URL)
    time.sleep(3)
    assert "avrora.ua" in driver.current_url.lower()

    search_query(driver, "чашка", submit=True)
    time.sleep(2)

    open_first_product(driver)

    # Якщо клік був по підказці пошуку — відкриваємо перший товар на сторінці результатів
    time.sleep(2)
    if not driver.find_elements(By.CSS_SELECTOR, "[id^='button_cart_'], .ty-btn__add-to-cart"):
        open_first_product(driver)

    heading = find_first(
        driver,
        [
            (By.TAG_NAME, "h1"),
            (By.CSS_SELECTOR, ".ty-product-block-title"),
        ],
        timeout=15,
    )
    assert len(heading.text.strip()) > 0, "Заголовок товару порожній"

    buy_btn = find_first(
        driver,
        [
            (By.CSS_SELECTOR, "[id^='button_cart_']"),
            (By.CSS_SELECTOR, ".ty-btn__add-to-cart"),
            (By.XPATH, "//button[contains(., 'Купити') or contains(., 'У кошик')]"),
        ],
        timeout=12,
    )
    safe_click(driver, buy_btn)
    time.sleep(2)

    page_text = driver.page_source.lower()
    assert any(word in page_text for word in ["кошик", "оформити", "товар"]), (
        "Не знайдено підтвердження додавання товару до кошика"
    )


def test_02_catalog_filter_and_product(driver):
    """TC_AUTO_02: Перехід у каталог -> застосування фільтра -> відкриття картки товару."""
    driver.get(BASE_URL)
    time.sleep(2)

    category_link = find_first(
        driver,
        [
            (By.XPATH, "//a[contains(., 'Посуд') or contains(., 'Для дому') or contains(., 'Акції')]"),
            (By.CSS_SELECTOR, ".ty-menu__item a[href^='https://avrora.ua/']"),
            (By.CSS_SELECTOR, "nav a[href^='https://avrora.ua/']"),
            (By.CSS_SELECTOR, "a[href*='aktsiyi'], a[href*='posud'], a[href*='dlya-domu']"),
        ],
        timeout=15,
    )
    safe_click(driver, category_link)
    time.sleep(2.5)

    # Застосовуємо перший видимий фільтр-чекбокс, якщо є на сторінці
    filters = driver.find_elements(By.CSS_SELECTOR, ".ty-product-filters input[type='checkbox']")
    for checkbox in filters:
        if checkbox.is_displayed():
            safe_click(driver, checkbox)
            time.sleep(2)
            break

    open_first_product(driver)

    heading = find_first(
        driver,
        [
            (By.TAG_NAME, "h1"),
            (By.CSS_SELECTOR, ".ty-product-block-title"),
        ],
        timeout=15,
    )
    assert len(heading.text.strip()) > 0, "Не вдалося відкрити картку товару з каталогу"


def test_03_negative_search_and_navigation(driver):
    """TC_AUTO_03: Негативний пошук -> перевірка повідомлення -> повернення на головну."""
    driver.get(BASE_URL)
    time.sleep(2)

    # Вводимо неіснуючий запит (працює і з живим пошуком, і зі сторінкою результатів)
    search_query(driver, "qwerty99999xyz", submit=True)
    time.sleep(2.5)

    page_text = driver.page_source.lower()
    not_found_elements = driver.find_elements(
        By.CSS_SELECTOR, ".not-found-search, .ty-no-items"
    )
    assert not_found_elements or any(
        phrase in page_text
        for phrase in ["нічого не знайдено", "не знайдено", "товарів не знайдено", "0 товар"]
    ), "Не відобразилось повідомлення про відсутність результатів пошуку"

    logo = find_first(
        driver,
        [
            (By.CSS_SELECTOR, ".ty-logo-container a"),
            (By.CSS_SELECTOR, "header a[href='https://avrora.ua/']"),
            (By.CSS_SELECTOR, "header a[href='/']"),
            (By.CSS_SELECTOR, "a.logo"),
        ],
        timeout=12,
    )
    safe_click(driver, logo)
    time.sleep(2)

    assert "avrora.ua" in driver.current_url.lower()
    home_element = find_first(
        driver,
        [
            (By.ID, "search_input"),
            (By.TAG_NAME, "h1"),
            (By.CSS_SELECTOR, ".ty-mainbox-simple-title"),
            (By.CSS_SELECTOR, ".ty-mainbox-title"),
        ],
        timeout=10,
    )
    assert home_element.is_displayed()