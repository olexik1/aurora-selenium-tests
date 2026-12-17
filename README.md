# Aurora QA — Selenium Automated Tests

Автоматизовані E2E UI-тести вебзастосунку [avrora.ua](https://avrora.ua/) на базі **Python + Selenium WebDriver + pytest** (також у репозиторії збережено сценарії **Selenium IDE** — `Aurora_Tests.side` і згенерований HTML-звіт `report.html`).

## Структура репозиторію
- `test_avrora.py` — набір E2E-автотестів на Selenium WebDriver + pytest.
- `requirements.txt` — залежності проєкту.
- `Aurora_Tests.side` — проєкт із 3 записаними сценаріями Selenium IDE.
- `report.html` — звіт проходження тестів (`pytest-html`).

## Покриті E2E-сценарії
1. `test_01_search_and_cart_e2e` — пошук товару (`чашка`), перехід у картку товару, перевірка заголовка `<h1>` та додавання до кошика.
2. `test_02_catalog_filter_and_product` — навігація в каталог, застосування фільтра та відкриття картки товару.
3. `test_03_negative_search_and_navigation` — негативний пошук неіснуючого товару (`qwerty99999xyz`), перевірка повідомлення про відсутність результатів та повернення на головну через логотип.

## Особливості запуску (Cloudflare WAF)
Сайт `avrora.ua` захищений **Cloudflare WAF**, який блокує стандартні ізольовані сесії `ChromeDriver` (відповідь *"Sorry, you have been blocked"*). Для стабільного прогону тести підключаються до локального вікна Chrome через протокол віддаленого налагодження (`debuggerAddress: 127.0.0.1:9222`).

## Інструкція із запуску

### 1. Встановлення залежностей
```bash
pip install -r requirements.txt
```

### 2. Запуск Chrome у режимі налагодження (Windows PowerShell)
```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\temp\chrome_qa"
```
У відкритому вікні браузера перейдіть на `https://avrora.ua/` та переконайтесь, що сторінка успішно завантажилась.

### 3. Запуск тестів і генерація HTML-звіту
У другому вікні термінала виконайте:
```powershell
pytest -v --html=report.html --self-contained-html
```
Після завершення прогону відкрийте згенерований файл `report.html` у браузері.