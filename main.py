from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth
import time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    
    stealth = Stealth()
    stealth.apply_stealth_sync(page)
    
    page.goto("https://ozon.ru")
    page.get_by_placeholder("Искать на Ozon").click()
    page.get_by_placeholder("Искать на Ozon").fill("iPhone 16")
    page.locator('button[aria-label="Поиск"]').click() 

    time.sleep(10)

    browser.close()