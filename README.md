# High-Performance Async Web Crawler

A high-concurrency web scraper built with **Python 3.12, Aiohttp, and PostgreSQL**. This project demonstrates how to handle I/O-bound tasks efficiently using an asynchronous event loop, capable of scraping and normalizing data from hundreds of pages in seconds.

## 🚀 Key Features
*   **Asynchronous Architecture:** Uses `asyncio` and `aiohttp` to perform non-blocking network requests, achieving significant speed improvements over synchronous scrapers.
*   **Data Persistence:** Implements a normalized SQL schema in **PostgreSQL** using the `asyncpg` driver for high-throughput data insertion.
*   **Concurrency Control:** Utilizes `asyncio.Semaphore` to rate-limit requests, ensuring polite crawling and preventing server overload.
*   **Robust Parsing:** Extracts structured data (Title, Price, Availability) using `BeautifulSoup4` with error handling for malformed HTML.
*   **Linux Native:** Developed and tested in a Linux environment (Ubuntu/WSL).

## 🛠️ Tech Stack
*   **Language:** Python 3.12
*   **Networking:** Aiohttp (Async HTTP Client)
*   **Database:** PostgreSQL (Asyncpg)
*   **Parser:** BeautifulSoup4
*   **Environment:** Linux / Docker Container

## 📊 Performance
On a standard container, this engine processes **100+ pages in < 2.0 seconds** by leveraging concurrent execution, compared to ~15+ seconds for a traditional linear approach.

## ⚙️ How to Run

### 1. Prerequisites
*   Python 3.10+
*   PostgreSQL installed and running

### 2. Setup
Clone the repository and install dependencies:
```bash
git clone https://github.com/Shreya9424/async-web-crawler.git
cd async-web-crawler
pip install -r requirements.txt
CREATE DATABASE crawler_db;

\c crawler_db;

CREATE TABLE books (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    price TEXT,
    availability TEXT,
    url TEXT UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

 Run the Crawler
code
Bash
python main.py