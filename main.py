from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth
from data.models import init_db, Session
import os
from parser.parser_funcs import parse_current_page, ozon_date_to_datetime
from data.models import Product
from datetime import datetime


def main():

    if not os.path.exists('data/snatch.db'):
        init_db()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
    
        stealth = Stealth()
        stealth.apply_stealth_sync(page)
    
        page.goto("https://ozon.ru")
        page.get_by_placeholder("Искать на Ozon").click()
        page.get_by_placeholder("Искать на Ozon").fill("Гидрогелевая пленка для iPhone 17 Pro")
        page.locator('button[aria-label="Поиск"]').click() 
        page.wait_for_selector('.tile-root', timeout=100000, state='attached')

        #time.sleep(10)
        products = parse_current_page(page)
        browser.close()

        session = Session()

        def save_to_db(products, session):
            saved_count = 0
            for product in products:

                new_product = Product(
                    name=product['name'][:250],
                    price=float(product['old_price']),
                    disc_price=float(product['price']),
                    rating=product['rating'],
                    reviews=product['reviews'],
                    marketplace='Ozon',
                    collection_date=datetime.now(),
                    delivery_date=ozon_date_to_datetime(product['delivery_date']),
                    link=product['link'][:500]
                )
                session.add(new_product)
                saved_count += 1
                session.commit()
            return saved_count
        
    count = save_to_db(products, session)     
    
    session.close()
    print(f'Сохранено {count} новых товаров')
if __name__ == "__main__":
    main()