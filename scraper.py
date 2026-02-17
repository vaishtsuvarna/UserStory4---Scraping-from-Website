import requests
from bs4 import BeautifulSoup
import csv
import time
import logging
from typing import List, Dict, Optional
from datetime import datetime
import sys

#logging information or messages
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger=logging.getLogger(__name__)

#to track the errors and books scraped
books_scraped = 0
errors_count = 0

URL = "http://books.toscrape.com/"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

#fetches html content and parses it
def get_page_content(url: str) -> Optional[BeautifulSoup]:
    
    try:
        response = requests.get(url, headers=HEADERS, timeout=10) #send request w/ 10sec timeout   
        response.raise_for_status()  # raise exception for bad status
        soup = BeautifulSoup(response.content, 'html.parser')     #parse html content
        
        #logger.info("Successfully fetched: {url}")
        return soup                      #returns parsed html content
        
    except requests.exceptions.HTTPError as e:
        logger.error("HTTP Error for {url}: {e}")      #handle http errors
        return None
        
    except requests.exceptions.Timeout:
        logger.error("Timeout error for {url}")  #handle timeout errors
        return None
        
    except requests.exceptions.ConnectionError:
        logger.error("Connection error for {url}")      #handle connection errors
        return None
        
    except Exception as e:
        logger.error("Unexpected error fetching {url}: {e}")  #catch any other unexpected errors
        return None

#converts price from string to float
def clean_price(price_string: str) -> Optional[float]:
    try:
        #removes currency symbols and whitespace
        cleaned = price_string.replace('£', '').replace('$', '').replace('€', '').strip()
        return float(cleaned)
    except (ValueError, AttributeError):
        return None
    
#parses rating from css class name to int
def parse_rating(rating_class: str) -> Optional[int]:
    
    rating_map = {
        'One': 1,
        'Two': 2,
        'Three': 3,
        'Four': 4,
        'Five': 5
    }
    
    try:
        #extract rating word from class (e.g., "star-rating Three" -> "Three")
        for word in rating_class.split():
            if word in rating_map:
                return rating_map[word]
        return None
    except:
        return None
    
#extract all data from single book likr tittle, price, rating, availability and url
def extract_book_data(book_element) -> Optional[Dict[str, any]]:
    #book_element is beautifulsoup elemet containing book information
    global errors_count
    
    try:    #extract title
        title_elem = book_element.find('h3').find('a')
        title = title_elem['title'] if title_elem else None
        
        #extract price
        price_elem = book_element.find('p', class_='price_color')
        price_raw = price_elem.text if price_elem else None
        price = clean_price(price_raw) if price_raw else None
        
        #extract rating
        rating_elem = book_element.find('p', class_='star-rating')
        rating = None
        if rating_elem:
            rating_class = rating_elem.get('class', [])
            if len(rating_class) > 1:
                rating = parse_rating(' '.join(rating_class))
        
        #extract availability
        availability_elem = book_element.find('p', class_='instock availability')
        availability = availability_elem.text.strip() if availability_elem else 'Unknown'
        
        #extract product URL
        url_elem = book_element.find('h3').find('a')
        relative_url = url_elem['href'] if url_elem else None
        url = f"{URL}/{relative_url}" if relative_url else None
        
        #validates that we have at least title and price (critical fields)
        if not title or price is None:
            logger.error("Missing critical fields for book. Title: {title}, Price: {price}")
            errors_count += 1
            return None
        
        #returns book data dictionary
        return {
            'Title': title,
            'Price': price,
            'Rating': rating if rating else 'N/A',
            'Availability': availability,
            'URL': url
        }
        
    except Exception as e:
        #log any unexpected errors during extraction
        logger.error("Error extracting book data: {e}")
        errors_count += 1
        return None
    
#scrapes all books from the page_url 
def scrape_books_from_page(page_url: str) -> List[Dict[str, any]]:

    global books_scraped
    books = []
    
    soup = get_page_content(page_url)   #get page content
    if not soup:
        return books
  
    book_elements = soup.find_all('article', class_='product_pod')    #find all book elements 
    #logger.info("  Found {len(book_elements)} books on this page")
    
    #extract data from each book
    for book_elem in book_elements:
        book_data = extract_book_data(book_elem)
        if book_data:
            books.append(book_data)
            books_scraped += 1
    
    time.sleep(1)    #adds small delay between requests
    return books         #return list of dictonaries with book data

#generates urls for all pages
def get_all_page_urls() -> List[str]:
    page_urls = []
    
    soup = get_page_content(URL)    #get first page to determine total pages
    if not soup:
        logger.info("Failed to fetch base URL")
        return page_urls
    
    page_urls.append(URL)   #add first page
    pager = soup.find('li', class_='current')     #find pagination information
    
    if pager:
        #extract total pages from text like "Page 1 of 50"
        pager_text = pager.text.strip()
        try:
            total_pages = int(pager_text.split()[-1])
            logger.info(f"Total pages found: {total_pages}")
            
            #generate URLs for pages 2 to total_pages
            for page_num in range(2, total_pages + 1):
                page_url = f"{URL}/catalogue/page-{page_num}.html"
                page_urls.append(page_url)
                
        except (ValueError, IndexError):
            logger.error("Could not determine total pages, scraping first page only")
    else:
        logger.error("No pagination found, scraping first page only")
    
    return page_urls     #list of all page urls to scrape

#main scraper function to scrape books from all pages
def scrape_all_books() -> List[Dict[str, any]]:

    print("=" * 60)
    logger.info("Starting Book Scraping Process")
    print("=" * 60)
    
    all_books = []
    
    # Get all page URLs
    page_urls = get_all_page_urls()
    print(f"\nTotal pages to scrape: {len(page_urls)}")
    
    #loops and scrapes each page
    for idx, page_url in enumerate(page_urls, 1):
        #print(f"\n[Page {idx}/{len(page_urls)}] Scraping: {page_url}")
        books_from_page = scrape_books_from_page(page_url)
        all_books.extend(books_from_page)
    
    print("\n" + "=" * 60)
    logger.info("Scraping Complete!")
    logger.info(f"Total books scraped: {books_scraped}")
    logger.info(f"Errors encountered: {errors_count}")
    print("=" * 60)
    
    return all_books    #returns list of all scraped books

#save scraped data to csv file
def save_to_csv(books_data: List[Dict[str, any]], filename: str = 'books_data.csv'):
    try:
        if not books_data:
            print("No data to save")
            return
        
        fieldnames = ['Title', 'Price', 'Rating', 'Availability', 'URL']  # CSV columns
        
        # Write to CSV file
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()    
            writer.writerows(books_data)
        
        logger.info(f"\nData saved successfully to: {filename}")
        logger.info(f"Total records: {len(books_data)}")
        
    except IOError as e:
        logger.error(f"Error saving CSV file: {e}")
    
    except Exception as e:
        logger.error(f"Unexpected error saving CSV: {e}")

#checks if boook dictionaary has all required fields
def validate_data(book_dict: Dict[str, any]) -> bool:
 
    required_fields = ['Title', 'Price',  'Rating', 'Availability', 'URL']
    
    for field in required_fields:
        if field not in book_dict or book_dict[field] is None:
            return False
    
    return True   #returns true if valid

def main():
    global books_scraped, errors_count
    
    all_books = scrape_all_books()  # calling scrape function
 
    save_to_csv(all_books, 'books_data.csv')    #save as csv
    
    # Display summary
    print("\n" + "=" * 60)
    print("Scraping Summary")
    print("=" * 60)
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total Books Scraped: {books_scraped}")
    print(f"Total Errors: {errors_count}")
    if books_scraped + errors_count > 0:
        logger.info(f"Success Rate: {(books_scraped/(books_scraped + errors_count)*100):.2f}%")
    print("=" * 60)


if __name__ == "__main__":
    main()