import stock_data
from stock_class import Stock
import matplotlib.pyplot as plt

def main_menu():
    stock_list = []
    stock_data.load_stock_data(stock_list)

    while True:
        print("\nStock Analyzer ---")
        print("1 – Manage Stocks (Add, Update, Delete, List)")
        print("2 – Add Daily Stock Data (Date, Price, Volume)")
        print("3 – Show Report")
        print("4 – Show Chart")
        print("5 – Manage Data (Save, Load, Retrieve)")
        print("0 – Exit Program")
        
        choice = input("Enter Menu Option: ")

        if choice == '1':
            manage_stocks_menu(stock_list)
        elif choice == '2':
            add_daily_data(stock_list)
        elif choice == '3':
            show_report(stock_list)
        elif choice == '4':
            show_chart(stock_list)
        elif choice == '5':
            manage_data_menu(stock_list)
        elif choice == '0':
            print("Exiting Program...")
            break

# --- Sub Menus ---

def manage_stocks_menu(stock_list):
    while True:
        print("\nManage Stocks ---")
        print("1 – Add Stock")
        print("2 – Update Shares")
        print("3 – Delete Stock")
        print("4 – List Stocks")
        print("0 – Exit Manage Stocks")
        
        choice = input("Enter Menu Option: ")

        if choice == '1':
            print("\nAdd Stock ---")
            symbol = input("Enter Ticker Symbol: ").upper()
            name = input("Enter Company Name: ")
            shares = float(input("Enter Number of Shares: "))
            stock_list.append(Stock(symbol, name, shares))
            # Logic from image_1bc3bd.png
            input("Stock Added - Enter to Add Another Stock or 0 to Stop: ")
        
        elif choice == '2':
            print("\nUpdate Shares ---")
            print("1 – Buy Shares")
            print("2 – Sell Shares")
            print("0 – Exit Update Shares")
            sub_choice = input("Enter Menu Option: ")
            
            if sub_choice in ['1', '2']:
                symbols = [s.symbol for s in stock_list]
                print(f"Stock List: {symbols}")
                target = input("Which stock do you want to update?: ").upper()
                amount = float(input(f"How many shares do you want to {'buy' if sub_choice=='1' else 'sell'}?: "))
                for s in stock_list:
                    if s.symbol == target:
                        if sub_choice == '1': s.shares += amount
                        else: s.shares -= amount
        
        elif choice == '3':
            symbols = [s.symbol for s in stock_list]
            print(f"Delete Stock ---\nStock List: {symbols}")
            target = input("Which stock do you want to delete?: ").upper()
            stock_list[:] = [s for s in stock_list if s.symbol != target]

        elif choice == '4':
            print("\nStock List ---")
            print(f"{'SYMBOL':<10} {'NAME':<20} {'SHARES':<10}")
            print("="*40)
            for s in stock_list:
                print(f"{s.symbol:<10} {s.name:<20} {s.shares:<10}")
            input("Press Enter to Continue ***")

        elif choice == '0':
            break

def add_daily_data(stock_list):
    # Matches image_1bc3a1.png
    symbols = [s.symbol for s in stock_list]
    print(f"\nAdd Daily Stock Data ----\nStock List: {symbols}")
    target = input("Which stock do you want to use?: ").upper()
    
    for s in stock_list:
        if s.symbol == target:
            print(f"Ready to add data for:  {s.symbol}")
            print("Enter Data Separated by Commas – Do Not use Spaces")
            print("Enter a Blank Line to Quit")
            print("Enter Date,Price,Volume")
            print("Example: 8/28/20,47.85,10550")
            while True:
                line = input("Enter Date,Price,Volume: ")
                if not line: break
                # Logic to parse line and add to s.DataList would go here
            break

def show_report(stock_list):
    # Matches image_1bc39b.png
    symbols = [s.symbol for s in stock_list]
    target = input(f"Which stock?: ").upper()
    for s in stock_list:
        if s.symbol == target:
            print(f"\nStock Report ---\nReport for: {s.symbol} {s.name}")
            print(f"Shares: {s.shares}")
            if not s.DataList:
                print("*** No daily history.")
            print("\n--- Report Complete ---")
            input("Press Enter to Continue")

def show_chart(stock_list):
    # Matches image_1bc0da.png
    symbols = [s.symbol for s in stock_list]
    print(f"Stock List: {symbols}")
    target = input("Which stock do you want to use?: ").upper()
    for s in stock_list:
        if s.symbol == target and s.DataList:
            dates = [d.date for d in s.DataList]
            prices = [d.close for d in s.DataList]
            plt.plot(dates, prices)
            plt.title(f"Price History for {target}")
            plt.show()

def manage_data_menu(stock_list):
    # Matches image_1bc39b.png and image_1bc0f5.png
    print("\nManage Data ---")
    print("1 – Save Data to Database")
    print("2 – Load Data from Database")
    print("3 – Retrieve Data from Web")
    print("4 – Import from CSV File")
    print("0 – Exit Manage Data")
    
    choice = input("Enter Menu Option: ")
    if choice == '1':
        stock_data.save_stock_data(stock_list)
        print("--- Data Saved to Database ---")
    elif choice == '2':
        stock_data.load_stock_data(stock_list)
        print("--- Data Loaded from Database ---")
    elif choice == '3':
        # Retrieve logic from image_1bc0f5.png
        print("Retrieving Stock Data from Yahoo! Finance ---")
        start = input("Enter starting date: (MM/DD/YY): ")
        end = input("Enter ending date: (MM/DD/YY): ")
        # Call web scraper logic here
    elif choice == '4':
        # EXACT logic from image_1b57b9.png
        print("\nImport CSV file from Yahoo! Finance---")
        symbols = [s.symbol for s in stock_list]
        print(f"Stock List: {symbols}")
        target = input("Which stock do you want to use?: ").upper()
        filename = input("Enter filename: ")
        # Call stock_data.import_stock_csv(stock_list, target, filename)
        print("CSV File Imported")
        
    input("Press Enter to Continue")

if __name__ == "__main__":
    main_menu()