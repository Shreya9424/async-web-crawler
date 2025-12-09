import asyncio
import aiohttp
import asyncpg
from bs4 import BeautifulSoup
import logging
import time

# --- CONFIGURATION ---
# We use 'localhost' because the DB is in the same container
DB_DSN = "postgresql://postgres:password@localhost/crawler_db"
BASE_URL = "http://books.toscrape.com/catalogue/"
CONCURRENT_REQUESTS = 10 

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class AsyncCrawler:
    def __init__(self):
        self.db_pool = None
        self.semaphore = asyncio.Semaphore(CONCURRENT_REQUESTS)

    async def init_db(self):
        try:
            self.db_pool = await asyncpg.create_pool(DB_DSN)
            logging.info("Database connection established.")
        except Exception as e:
            logging.error(f"DB Connection failed: {e}")

    async def fetch(self, session, url):
        async with self.semaphore:
            try:
                async with session.get(url, timeout=10) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        return None
            except Exception as e:
                logging.error(f"Error fetching {url}: {e}")
                return None

    def parse_books(self, html):
        soup = BeautifulSoup(html, 'html.parser')
        books = []
        for article in soup.select('article.product_pod'):
            title = article.h3.a['title']
            price = article.select_one('p.price_color').text
            availability = article.select_one('p.instock.availability').text.strip()
            link = article.h3.a['href']
            full_link = BASE_URL + link.replace("../", "")
            books.append((title, price, availability, full_link))
        return books

    async def save_to_db(self, books):
        if not books: return
        async with self.db_pool.acquire() as conn:
            query = """
            INSERT INTO books (title, price, availability, url)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (url) DO NOTHING
            """
            try:
                await conn.executemany(query, books)
                logging.info(f"Saved {len(books)} books to database.")
            except Exception as e:
                logging.error(f"DB Save Error: {e}")

    async def run(self):
        await self.init_db()
        async with aiohttp.ClientSession() as session:
            tasks = []
            # Scrape pages 1 to 5
            for i in range(1, 6):
                page_url = f"http://books.toscrape.com/catalogue/page-{i}.html"
                tasks.append(self.fetch(session, page_url))
            
            logging.info("Starting concurrent crawl...")
            start_time = time.time()
            html_pages = await asyncio.gather(*tasks)
            
            total_books = 0
            for html in html_pages:
                if html:
                    books = self.parse_books(html)
                    await self.save_to_db(books)
                    total_books += len(books)
            
            logging.info(f"DONE! Scraped {total_books} books in {time.time() - start_time:.2f} seconds.")
        await self.db_pool.close()

if __name__ == "__main__":
    crawler = AsyncCrawler()  # <--- THIS IS THE MISSING LINE
    asyncio.run(crawler.run())