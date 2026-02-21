import asyncio
from pyppeteer import launch

async def init_browser(HEAD):
    options = {
        "headless": HEAD,
        "args": [
            "--disable-blink-features=AutomationControlled",
            "--start-maximized",
            "--disable-infobars",
            "--disable-web-security",
            "--disable-extensions",
            "--no-sandbox",
            "--disable-setuid-sandbox",
        ],
        "ignoreHTTPSErrors": True
    }
    return await launch(options)