from playwright.sync_api import sync_playwright
import pandas as pd
from pathlib import Path

BASE_URL = "https://www.okmarket.ru/stores/moskva/"
OUTPUT_FILE = Path("okmarket_shops.csv")
PAGE_TIMEOUT = 60_000
LOAD_DELAY = 10_000

def save_to_csv(data, file_path):
    """
    Сохраняет собранные данные в CSV.
    """
    df = pd.DataFrame(data)
    df.to_csv(file_path, index=False, encoding="utf-8-sig")

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)

        page = browser.new_page(
            viewport={"width": 1920, "height": 1080}
        )

        page.goto(BASE_URL, wait_until="domcontentloaded", timeout=PAGE_TIMEOUT)

        # Даем Vue время загрузить данные магазинов
        page.wait_for_timeout(LOAD_DELAY)

        shops = page.evaluate("""
        () => {
            function findVueWithShops() {
                const elements = Array.from(document.querySelectorAll("*"));

                for (const el of elements) {
                    if (el.__vue__ && el.__vue__.shops) {
                        return el.__vue__;
                    }
                }

                return null;
            }

            const vue = findVueWithShops();

            if (!vue) {
                return [];
            }

            return vue.shops.map(shop => ({
                name: shop.name || "",
                address: shop.address || "",
                url: shop.url || "",
                latitude: shop.latitude || shop.lat || "",
                longitude: shop.longitude || shop.lon || shop.lng || ""
            }));
        }
        """)

        print("Найдено магазинов:", len(shops))

        for shop in shops:
            print(shop["name"], "|", shop["address"])

        browser.close()
        save_to_csv(shops, OUTPUT_FILE)

if __name__ == "__main__":
    main()