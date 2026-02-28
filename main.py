from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth
import time
from data.models import init_db, Session
import os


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
        cards = page.locator('.tile-root').all()
        stats = {
            'total': 0,
            'success': 0,
            'failed': 0,
            'skipped': 0
        }
        stats['total'] = len(cards)
        print(stats['total'])

        product = {}
        
        def parse_single_card(card):
            name_element = card.locator('span.tsBody500Medium').first

            if name_element.count() == 0:
                name_element = card.locator('[class*="tsBody500"]').first

            if name_element.count() == 0:
                return None
            
            name_text = name_element.text_content()
            if not name_text or not name_text.strip():
                return None
            
            product['name'] = name_text.strip()
            print(product['name'])
        
        for index, card in enumerate(cards, 1):
                card.scroll_into_view_if_needed()
                page.wait_for_timeout(500)
                    
                product = parse_single_card(card)

        #time.sleep(10)

        browser.close()

    session.close()

if __name__ == "__main__":
    main()