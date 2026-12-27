"""Criação do Chrome. O driver é baixado pelo próprio Selenium."""

from collections.abc import Iterator
from contextlib import contextmanager

from selenium import webdriver
from selenium.webdriver.chrome.options import Options


@contextmanager
def open_browser(headless: bool = True) -> Iterator[webdriver.Chrome]:
    """Abre o Chrome e garante que ele seja fechado."""
    options = Options()
    options.page_load_strategy = "eager"  # Não espera imagens e anúncios.
    options.add_argument("--window-size=1366,900")
    if headless:
        options.add_argument("--headless=new")
    driver = webdriver.Chrome(options=options)
    try:
        driver.set_page_load_timeout(45)
        yield driver
    finally:
        driver.quit()
