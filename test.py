import os
import csv

# Test configuration
CSV_FILENAME = 'books_data.csv'
LOG_FILENAME = 'scraper.log'

#verify csv file download
def test_case_1(): 
    print("Test case 1: Verify CSV File Download")
    
    # Check if CSV file exists
    if not os.path.exists(CSV_FILENAME):
        print(f"Fail: CSV file '{CSV_FILENAME}' does not exist")
        return False
    
    # Check if file is not empty
    file_size = os.path.getsize(CSV_FILENAME)
    if file_size == 0:
        print("Fail: CSV file is empty")
        return False
    print(f"CSV file exists: {CSV_FILENAME} and is not empty")
    print("Test case 1 passed\n")
    return True

#verifies if data is correctly extracted and saved in csv
def test_case_2():
    print("\n" + "="*60)
    print("Test case 2: Verify CSV File Extraction")
    
    expected_header = ['Title', 'Price', 'Rating', 'Availability', 'URL']
    try:
        with open(CSV_FILENAME, 'r', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            
            # Read and verify header
            header = next(reader)
            if header != expected_header:
                print(f"Fail: Header mismatch")
                print(f"   Expected: {expected_header}")
                print(f"   Got: {header}")
                return False
            
            # Verify data rows exist
            data_rows = list(reader)
            if len(data_rows) == 0:
                print("Fail: No data rows found")
                return False
            print(f"Found {len(data_rows)} data rows")
            
        print("Test case 2 Passed\n")
        return True  
    except Exception as e:
        print(f"Fail: Error reading CSV - {e}")
        return False

#makes sure csv is valid format w/ proper structure
def test_case_3():
    print("\n"+"="*60)
    print("Test case 3: Validate File Type and Format")
    
    if not CSV_FILENAME.endswith('.csv'):  # Check file extension
        print(f"Fail: Invalid file extension")
        return False
    
    # Validate CSV can be parsed
    try:
        with open(CSV_FILENAME, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            first_row = next(reader)
            print(f"CSV is parseable (first row has {len(first_row)} fields)")      
        print("Test case 3 Passed\n")
        return True
        
    except csv.Error as e:
        print(f"Fail: CSV parsing error - {e}")
        return False
    except StopIteration:
        print("Fail: CSV has no data rows")
        return False
    except Exception as e:
        print(f"Fail: Unexpected error - {e}")
        return False

#checks all required columns exist with correct data types
def test_case_4():
    print("\n"+"="*60)
    print("Test case 4: Validate Data Structure")
    
    required_columns = ['Title', 'Price', 'Rating', 'Availability', 'URL']
    try:
        with open(CSV_FILENAME, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            
            rows_checked = 0
            for row in reader:
                for col in required_columns:   # Check required columns exist
                    if col not in row:
                        print(f"Fail: Required column '{col}' missing")
                        return False
                
                # Validate Title (string, not empty)
                if not isinstance(row['Title'], str) or len(row['Title']) == 0:
                    print(f"Fail: Title is invalid")
                    return False
                
                # Validate Price (can convert to float, positive)
                try:
                    price = float(row['Price'])
                    if price <= 0:
                        print(f"Fail: Price must be positive")
                        return False
                except ValueError:
                    print(f"Fail: Price '{row['Price']}' is not a valid number")
                    return False
                
                # Validate Rating (int 1-5 or 'N/A')
                if row['Rating'] != 'N/A':
                    try:
                        rating = int(row['Rating'])
                        if rating not in [1, 2, 3, 4, 5]:
                            print(f"Fail: Rating {rating} not in range 1-5")
                            return False
                    except ValueError:
                        print(f"Fail: Rating '{row['Rating']}' is not valid")
                        return False
                
                # Validate Availability (string, not empty)
                if not isinstance(row['Availability'], str) or len(row['Availability']) == 0:
                    print(f"Fail: Availability is invalid")
                    return False
                
                # Validate URL (string, starts with http)
                if not isinstance(row['URL'], str) or not row['URL'].startswith('http'):
                    print(f"Fail: URL is invalid")
                    return False
                
                rows_checked += 1
                
                if rows_checked >= 10:     # Check first 10 rows for performance
                    break
            
            print(f"All required columns present: {required_columns}")
            print(f"Data types validated for {rows_checked} rows")
            print(f"  - Title: string (not empty)")
            print(f"  - Price: float (positive)")
            print(f"  - Rating: int (1-5) or 'N/A'")
            print(f"  - Availability: string")
            print(f"  - URL: valid URL format")
        
        print("Test case 4 passed\n")
        return True
        
    except Exception as e:
        print(f"Fail: Error during validation - {e}")
        return False

#checks if scraper handles invalid or missing data
def test_case_5():
    print("\n"+"="*60)
    print("Test case 5: Handle Missing or Invalid Data")
    
    # Check if log exists
    if os.path.exists(LOG_FILENAME):
        log_size = os.path.getsize(LOG_FILENAME)
        
        # Read log file
        with open(LOG_FILENAME, 'r') as logfile:
            log_content = logfile.read()
            if 'ERROR' in log_content:
                error_count = log_content.count('ERROR')
                print(f"Errors were logged: {error_count} errors found")
    else:
        print("No error log found (no errors occurred)")
    
    # Verify CSV was created despite potential errors
    if not os.path.exists(CSV_FILENAME):
        print("Fail: CSV file not created (scraper may have crashed)")
        return False
    
    # Verify CSV has data
    with open(CSV_FILENAME, 'r', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        next(reader)  # Skip header
        data_rows = list(reader)
        
        if len(data_rows) == 0:
            print("Fail: No books scraped (all data invalid)")
            return False
        print(f"Valid books scraped: {len(data_rows)} books")
    
    print("Scraper handled errors")
    print("Test case 5 PASSED\n")
    return True




def run_all_tests():
    print("Starting Testing")
    print("="*60)
    
    # Check if CSV exists before running tests
    if not os.path.exists(CSV_FILENAME):
        print("\n WARNING: books_data.csv not found!")
        print("Please run scraper.py first to generate the CSV file:")
        print("    python scraper.py")
        print("\nThen run tests again:")
        print("    python test_scraper.py\n")
        return False
    
    # Run all test cases
    results = []
    
    results.append(("Test Case 1", test_case_1()))
    results.append(("Test Case 2", test_case_2()))
    results.append(("Test Case 3", test_case_3()))
    results.append(("Test Case 4", test_case_4()))
    results.append(("Test Case 5", test_case_5()))
    
    print("\n" + "="*60)
    print("Test Summary")
  
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "Passed" if result else "Failed"
        print(f"{test_name}: {status}")
    
    print("="*60)
    print(f"Total Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    return passed == total


if __name__ == '__main__':
    success = run_all_tests()
    
    if success:
        print("\nAll tests passed successfully!")
        exit(0)
    else:
        print("\nSome tests failed. Please review the output above.")
        exit(1)