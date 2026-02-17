import csv
import heapq
from typing import List, Dict

# price range options
PRICE_RANGES = {
    '1': ('£1 - £20', 1.0, 20.0),
    '2': ('£20 - £40', 20.0, 40.0),
    '3': ('£40 - £60', 40.0, 60.0),
    '4': ('£1 - £60', 1.0, 60.0),
}

#loads books from the csv file
def load_books_from_csv(filename: str = 'books_data.csv') -> List[Dict]:
    books = []
    try:
        with open(filename, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                try:
                    #skip books with missing or invalid data
                    if row['Rating'] == 'N/A' or not row['Price']:
                        continue
                    books.append({
                        'Title': row['Title'],
                        'Price': float(row['Price']),
                        'Rating': int(row['Rating']),
                        'Availability': row['Availability'],
                    })
                except (ValueError, KeyError):
                    continue
    except FileNotFoundError:
        print("Error: books_data.csv not found. Please run scraper.py first!")
        exit()
    return books


# uses max-heap to get top N books sorted by rating (high to low), then price (low to high)
def get_top_books(books: List[Dict], min_rating: int, price_pref: str, top_n: int) -> List[Dict]:

    label, min_price, max_price = PRICE_RANGES[price_pref]

    # filter books by minimum rating AND price range
    filtered_books = [
        b for b in books
        if b['Rating'] >= min_rating and min_price <= b['Price'] <= max_price
    ]

    if not filtered_books:
        print(f"\nNo books found with rating >= {min_rating} in the {label} range.")
        print("Try a lower rating or a different price range!")
        return []

    # max-heap: sort by rating descending (-rating), then price ascending
    # heapq is min-heap by default, so negate rating to get highest first
    heap = []
    for book in filtered_books:
        heapq.heappush(heap, (-book['Rating'], book['Price'], book['Title'], book))

    #extract top N books from heap
    top_books = []
    for _ in range(min(top_n, len(heap))):
        _, _, __, book = heapq.heappop(heap)
        top_books.append(book)

    return top_books


#prints books in a clean tabular format in the terminal
def print_table(books: List[Dict], min_rating: int, price_pref: str):

    # column widths
    col_rank = 5
    col_title = 50
    col_price = 12
    col_rating = 8
    col_avail = 20

    total_width = col_rank + col_title + col_price + col_rating + col_avail + 6

    print("\n" + "=" * total_width)
    print(f"  Top {len(books)} Recommendations  ")
    print("=" * total_width)
    header_fmt = f"{{:<{col_rank}}} {{:<{col_title}}} {{:>{col_price}}} {{:>{col_rating}}} {{:<{col_avail}}}"
    print(header_fmt.format('Rank', 'Title', 'Price', 'Rating', 'Availability'))
    print('-' * total_width)

    for idx, book in enumerate(books, 1):
        title = (book['Title'][:col_title-3] + '...') if len(book['Title']) > col_title else book['Title']
        # show stars for numeric ratings, otherwise show the value directly
        stars_display = '★' * book['Rating'] if isinstance(book['Rating'], int) else str(book['Rating'])
        price_str = f"£{book['Price']:.2f}"
        row_fmt = f"{{:<{col_rank}}} {{:<{col_title}}} {{:>{col_price}}} {{:>{col_rating}}} {{:<{col_avail}}}"
        print(row_fmt.format(idx, title, price_str, stars_display, book.get('Availability', '')))

    print("=" * total_width)


# gets user input for rating and price preference
def get_user_input():
    print("Book recommender")

    #get minimum rating
    while True:
        try:
            min_rating = int(input("\nEnter minimum star rating (1-5): "))
            if 1 <= min_rating <= 5:
                break
            print("Please enter a number between 1 and 5.")
        except ValueError:
            print("Invalid input. Please enter a number.")

    # get price range
    print("\nSelect Price Range:")
    print("  1 → £1 - £20")
    print("  2 → £20 - £40")
    print("  3 → £40 - £60")
    print("  4 → Any Price  £1 - £60")
    while True:
        price_pref = input("\nEnter choice (1/2/3/4): ").strip()
        if price_pref in ['1', '2', '3', '4']:
            break
        print("Please enter 1, 2, 3, or 4.")

    #get number of book reccomendations
    while True:
        try:
            top_n = int(input("\nHow many recommendations?: "))
            if top_n > 0:
                break
            print("Please enter a positive number.")
        except ValueError:
            print("Invalid input. Please enter a number.")

    return min_rating, price_pref, top_n

# main function
def main():
    books = load_books_from_csv('books_data.csv')
    
    min_rating, price_pref, top_n = get_user_input()

    top_books = get_top_books(books, min_rating, price_pref, top_n)

    if top_books:
        print_table(top_books, min_rating, price_pref)


if __name__ == "__main__":
    main()
