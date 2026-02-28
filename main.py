TICK = 10
HEAD = True

from data.models import init_db
from datetime import datetime
import argparse, time, asyncio, os
from parser.parser_funcs import init_browser


async def main():
    start_time = time.time()

    browser = await init_browser(True)

    page = await browser.newPage()
    await page.goto('https://www.ozon.ru/', waitUntil='networkidle2')

    await asyncio.sleep(100)

    await browser.close()
    print("--- %s seconds ---" % (time.time() - start_time))

if __name__ == "__main__":
    asyncio.run(main())