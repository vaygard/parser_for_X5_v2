import re
from datetime import datetime
from typing import Optional, Union, List, Dict
from data.models import Product

class Parser:

    def __init__(self, session):
        self.session=session

    def save_to_db(self, products, session):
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
                    delivery_date=self.ozon_date_to_datetime(product['delivery_date']),
                    link=product['link'][:500]
                )
                session.add(new_product)
                saved_count += 1
                session.commit()
            products.clear()
            return saved_count
    
    def get_card_id(self, card):
        link = card.locator('a.tile-clickable-element').first
        if link.count() > 0:
            href = link.get_attribute('href')
            if href:
                return href

        name = card.locator('span.tsBody500Medium').first
        if name.count() > 0:
            return name.text_content() or str(card.evaluate('el => el.getBoundingClientRect().top'))

        return str(card.evaluate('el => el.getBoundingClientRect().top'))
    
    def parse_single_card(self, card):
        product = {
        'name': None,
        'link': None,
        'price': None,
        'old_price': None,
        'rating': None,
        'reviews': None,
        'delivery_date': None
        }
    
        name_element = card.locator('span.tsBody500Medium').first
        product['name'] = name_element.text_content()

        link_element = card.locator('a.tile-clickable-element').first
        product['link'] = 'https://ozon.ru' + link_element.get_attribute('href').strip()

        price_element = card.locator('span.tsHeadline500Medium').first
        price_text = price_element.text_content()
        product['price'] = self.extract_number(price_text)

        old_price_element = card.locator('span.tsBodyControl400Small.c35_3_12-b').first

        if old_price_element.count() == 0:
            old_price_element = card.locator('span[class*="c35_3_12-b"]').first

        old_price_text = old_price_element.text_content()
        product['old_price'] = self.extract_number(old_price_text)

        rating_element = card.locator('span[style*="textPremium"]').first

        if rating_element.count() == 0:
            rating_element = card.locator('[class*="rating"]').first            

        if rating_element.count() > 0:
            rating_text = rating_element.text_content()
            product['rating'] = float(rating_text.replace(',', '.')) if rating_text else None            

        reviews_element = card.locator('span[style*="textSecondary"]').first

        if reviews_element.count() == 0:
            reviews_element = card.locator('span:has-text("отзыв")').first            

        if reviews_element.count() > 0:
            reviews_text = reviews_element.text_content()
            product['reviews'] = self.extract_number(reviews_text)
        else:
            product['reviews'] = None                
        delivery_selectors = [
            '.b25_6_0-a9',
            '[class*="delivery"]',
        ]            

        for selector in delivery_selectors:
            delivery_element = card.locator(selector).first

            if delivery_element.count() > 0:
                delivery_text = delivery_element.text_content()

                if delivery_text and delivery_text.strip():
                    product['delivery_date'] = delivery_text.strip()
                    break
        else:
            product['delivery_date'] = None

        return product    
    
    def parse_current_page(self, page, timeout: int = 30000, max_scrolls: int = 10) -> List[Dict]:
        products = []
        processed_ids = set()
        scroll_attempts = 0
        no_new_cards_count = 0
        last_card_count = 0

        page.wait_for_selector('.tile-root', timeout=timeout, state='attached')
        page.wait_for_timeout(2000)

        while scroll_attempts < max_scrolls and no_new_cards_count < 3:
            scroll_attempts += 1

            current_cards = page.locator('.tile-root').all()
            current_count = len(current_cards)

            if current_count > last_card_count:
                last_card_count = current_count
                no_new_cards_count = 0
            else:
                no_new_cards_count += 1
                if no_new_cards_count >= 3:
                    break

            for card in current_cards:
                card_id = self.get_card_id(card)

                if card_id in processed_ids:
                    continue

                card.scroll_into_view_if_needed()
                page.wait_for_timeout(200)

                product = self.parse_single_card(card)

                if product:
                    products.append(product)
                    processed_ids.add(card_id)

            if no_new_cards_count == 0:
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                page.wait_for_timeout(2000)

            self.save_to_db(products=products, session=self.session)

        return products

    def ozon_date_to_datetime(self, date_str: str) -> datetime:

        if not date_str:
            return datetime.now()

        months = {
            'января': 1, 'февраля': 2, 'марта': 3, 'апреля': 4,
            'мая': 5, 'июня': 6, 'июля': 7, 'августа': 8,
            'сентября': 9, 'октября': 10, 'ноября': 11, 'декабря': 12
        }

        date_str = date_str.strip().lower()

        match = re.match(r'^(\d{1,2})\s+([а-я]+)(?:\s+(\d{4}))?$', date_str)

        if not match:
            print(f"⚠️ Не удалось распарсить дату: {date_str}")
            return datetime.now()

        day = int(match.group(1))
        month_name = match.group(2)
        year = int(match.group(3)) if match.group(3) else datetime.now().year

        if month_name not in months:
            print(f"⚠️ Неизвестный месяц: {month_name}")
            return datetime.now()

        month = months[month_name]

        try:
            return datetime(year, month, day)
        except ValueError as e:
            print(f"⚠️ Некорректная дата: {day}.{month}.{year} - {e}")
            return datetime.now()

    def parse_delivery_date(self, date_str: str) -> datetime:

        dt = self.ozon_date_to_datetime(date_str)
        now = datetime.now()

        if dt < now and dt.month < 6: 
            dt = dt.replace(year=now.year + 1)

        return dt

    def extract_number(self, text: Optional[str]) -> Optional[Union[float, int]]:    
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