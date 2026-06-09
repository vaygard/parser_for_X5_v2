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

       
        page.wait_for_timeout(LOAD_DELAY)

        shops = page.evaluate("""
            () => {
                const vueBlocks = Array.from(document.querySelectorAll("*"))
                    .map(element => element.__vue__)
                    .filter(Boolean);

                const marketBlock = vueBlocks.find(block => Array.isArray(block.shops));

                if (!marketBlock) {
                    return [];
                }

                return marketBlock.shops.map(item => ({
                    network: "О’КЕЙ",
                    name: item.name ?? "",
                    address: item.address ?? "",
                    url: item.url ?? "",
                    latitude: item.latitude ?? item.lat ?? "",
                    longitude: item.longitude ?? item.lon ?? item.lng ?? "",
                    metro: item.metro
                        ? item.metro.map(station => station.name).join("; ")
                        : "",
                    phone: item.phone
                        ? item.phone.map(phone => phone.label).join("; ")
                        : "",
                    work_time: item.time?.label ?? "",
                    features: item.features
                        ? item.features.map(feature => feature.name).join("; ")
                        : ""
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