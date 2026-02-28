from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth
from data.models import init_db, Session
import os
from parser.parser_funcs import parse_current_page


def main():

    if not os.path.exists('data/snatch.db'):
        init_db()
    
    session = Session()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
    
        stealth = Stealth()
        stealth.apply_stealth_sync(page)
    
        page.goto("https://ozon.ru")
        page.get_by_placeholder("Искать на Ozon").click()
        page.get_by_placeholder("Искать на Ozon").fill("iPhone 16")
        page.locator('button[aria-label="Поиск"]').click() 
        page.wait_for_selector('.tile-root', timeout=100000, state='attached')

        #time.sleep(10)
        print(parse_current_page(page))
        browser.close()

    session.close()

if __name__ == "__main__":
    main()