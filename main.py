from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth
import time
from data.models import init_db, Session
import os
import re
from typing import Optional, Union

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
        stats = len(cards)
        print(stats)

        def extract_number(text: Optional[str]) -> Optional[Union[float, int]]:
    
            cleaned = re.sub(r'\s+', '', text)
            cleaned = cleaned.replace(',', '.')
            numbers = re.findall(r'-?\d+\.?\d*', cleaned)
    
            if len(numbers) > 1:
                combined = ''.join(numbers)

                if '.' in combined:
                    return float(combined)
                else:
                    return int(combined)
                
            num_str = numbers[0]
            if '.' in num_str:
                return float(num_str)
            else:
                return int(num_str)

        def parse_single_card(card):
            name_element = card.locator('span.tsBody500Medium').first
            name_text = name_element.text_content()

            link_element = card.locator('a.tile-clickable-element').first
            href = link_element.get_attribute('href')

            price_element = card.locator('span.tsHeadline500Medium').first
            price_text = price_element.text_content()
            price = extract_number(price_text)

            old_price_element = card.locator('span.tsBodyControl400Small.c35_3_12-b').first
            if old_price_element.count() == 0:
                old_price_element = card.locator('span[class*="c35_3_12-b"]').first
            old_price_text = old_price_element.text_content()
            old_price = extract_number(old_price_text)

            rating_element = card.locator('span[style*="textPremium"]').first
            if rating_element.count() == 0:
                rating_element = card.locator('[class*="rating"]').first
            
            if rating_element.count() > 0:
                rating_text = rating_element.text_content()
                rating = float(rating_text.replace(',', '.')) if rating_text else None
            
            reviews_element = card.locator('span[style*="textSecondary"]').first
            if reviews_element.count() == 0:
                reviews_element = card.locator('span:has-text("отзыв")').first
            
            if reviews_element.count() > 0:
                reviews_text = reviews_element.text_content()
                reviews = extract_number(reviews_text)
            else:
                reviews = None
                
            delivery_selectors = [
                '.b25_6_0-a9',
                '[class*="delivery"]',
            ]
            
            for selector in delivery_selectors:
                delivery_element = card.locator(selector).first
                if delivery_element.count() > 0:
                    delivery_text = delivery_element.text_content()
                    if delivery_text and delivery_text.strip():
                        delivery_date = delivery_text.strip()
                        break
            else:
                delivery_date = None
            
            print(name_text.strip(), ', ', 'https://ozon.ru' + href.strip(), ', ',
                  price, ', ', old_price, ',', rating, ', ', reviews, ', ', delivery_date,'\n')
        
        for index, card in enumerate(cards, 1):
                page.mouse.wheel(0, 10)
                page.wait_for_timeout(500)
                parse_single_card(card)
                    

        #time.sleep(10)

        browser.close()

    session.close()

if __name__ == "__main__":
    main()