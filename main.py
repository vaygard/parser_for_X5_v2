from playwright.sync_api import sync_playwright
import pandas as pd

URL = "https://www.okmarket.ru/stores/moskva/"


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)

        page = browser.new_page(
            viewport={"width": 1920, "height": 1080}
        )

        page.goto(URL, wait_until="domcontentloaded", timeout=60000)

        # Даем Vue время загрузить данные магазинов
        page.wait_for_timeout(10000)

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
        pd.DataFrame(shops).to_csv("okmarket_shops.csv", index=False, encoding="utf-8-sig")

if __name__ == "__main__":
    main()