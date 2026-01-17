import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser
from datetime import datetime
import urllib.request
import urllib.parse
import json
import os
import threading

# Define stock categories and tickers
stock_categories = {
    'US Tech': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA', 'INTC', 'AMD'],
    'US Finance': ['JPM', 'V', 'BAC', 'WFC', 'C', 'GS', 'MS', 'AXP', 'PYPL'],
    'US Other': ['WMT', 'DIS', 'NFLX', 'BA', 'UBER', 'MCD', 'KO', 'PEP', 'NKE'],
    'Indian Large Cap': ['RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS',
                       'SBIN.NS', 'BHARTIARTL.NS', 'ITC.NS', 'KOTAKBANK.NS', 'LT.NS'],
    'Indian Auto': ['TATAMOTORS.NS', 'MARUTI.NS', 'M&M.NS', 'HEROMOTOCO.NS', 'BAJAJ-AUTO.NS',
                  'EICHERMOT.NS', 'TVSMOTOR.NS', 'ASHOKLEY.NS', 'BOSCHLTD.NS'],
    'Indian IT': ['TCS.NS', 'INFY.NS', 'WIPRO.NS', 'HCLTECH.NS', 'TECHM.NS',
                'MINDTREE.NS', 'LTTS.NS', 'MPHASIS.NS', 'PERSISTENT.NS']
}

# Flatten the list for all tickers
all_tickers = []
for category, tickers in stock_categories.items():
    all_tickers.extend(tickers)
all_tickers = sorted(list(set(all_tickers)))  # Remove duplicates

# Define time periods and intervals
period_options = {
    '1d': '1 Day',
    '5d': '5 Days',
    '1mo': '1 Month',
    '3mo': '3 Months',
    '6mo': '6 Months',
    '1y': '1 Year',
    '2y': '2 Years',
    '5y': '5 Years',
    'max': 'Maximum'
}

interval_options = {
    '1m': '1 Minute',
    '5m': '5 Minutes',
    '15m': '15 Minutes',
    '30m': '30 Minutes',
    '60m': '60 Minutes',
    '1d': '1 Day',
    '1wk': '1 Week',
    '1mo': '1 Month',
}

# Define chart types
chart_types = {
    'line': 'Line Chart',
    'candle': 'Candlestick Chart',
    'area': 'Area Chart',
    'bar': 'Bar Chart'
}

# Define chart indicators
chart_indicators = [
    ('Moving Average', 'ma'),
    ('Exponential Moving Average', 'ema'),
    ('MACD', 'macd'),
    ('RSI', 'rsi'),
    ('Bollinger Bands', 'bb')
]

# Function to fetch stock data
def fetch_stock_data(ticker, callback):
    def worker():
        try:
            # Construct a URL to Yahoo Finance API (public data)
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range=1mo"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            response = urllib.request.urlopen(req)
            data = json.loads(response.read().decode())
            callback(data, None)
        except Exception as e:
            callback(None, str(e))
    
    # Start the worker in a background thread
    thread = threading.Thread(target=worker)
    thread.daemon = True
    thread.start()

# Function to get alternative chart URLs from different providers
def get_alternative_chart_urls(ticker):
    # Remove any .NS suffix for some providers
    base_ticker = ticker.split('.')[0] if '.' in ticker else ticker
    
    # For Indian stocks, add NSE prefix for some providers
    india_suffix = ':NSE' if ticker.endswith('.NS') else ''
    
    return {
        'TradingView': f"https://www.tradingview.com/chart/?symbol={base_ticker}{india_suffix}",
        'Investing.com': f"https://www.investing.com/search/?q={base_ticker}",
        'MarketWatch': f"https://www.marketwatch.com/investing/stock/{base_ticker.lower()}",
        'Yahoo Finance': f"https://finance.yahoo.com/quote/{ticker}",
        'Google Finance': f"https://www.google.com/finance/quote/{base_ticker}{india_suffix}"
    }

# Function to create enhanced UI
def create_enhanced_ui():
    # Create main window with a modern look
    root = tk.Tk()
    root.title("Advanced Stock Market Analysis")
    root.geometry("900x700")
    root.configure(bg="#f0f2f5")
    
    # Configure styles for a modern look
    style = ttk.Style()
    try:
        style.theme_use("clam")  # Use clam theme for better look
    except tk.TclError:
        # Fallback to default if clam is not available
        pass
    
    # Define custom styles with more modern colors
    style.configure("TFrame", background="#f0f2f5")
    style.configure("Card.TFrame", background="#ffffff", relief="flat", borderwidth=0)
    style.configure("TLabel", background="#f0f2f5", font=("Arial", 11))
    style.configure("Card.TLabel", background="#ffffff", font=("Arial", 11))
    style.configure("Header.TLabel", font=("Arial", 16, "bold"), background="#f0f2f5")
    style.configure("Subheader.TLabel", font=("Arial", 14, "bold"), background="#ffffff")
    style.configure("TButton", font=("Arial", 11))
    style.configure("Primary.TButton", background="#3f7bf7")
    style.configure("TCheckbutton", background="#ffffff", font=("Arial", 11))
    style.map("TCheckbutton", background=[('active', '#f0f2f5')])
    style.configure("TLabelframe", background="#ffffff", bordercolor="#e1e5ea")
    style.configure("TLabelframe.Label", background="#f0f2f5", font=("Arial", 12, "bold"))
    style.configure("TCombobox", padding=3, font=("Arial", 11))
    
    # Create main container with padding
    main_frame = ttk.Frame(root, padding="20")
    main_frame.pack(fill="both", expand=True)
    
    # Create header section
    header_frame = ttk.Frame(main_frame)
    header_frame.pack(fill="x", pady=(0, 20))
    
    ttk.Label(header_frame, text="Advanced Stock Market Analysis", style="Header.TLabel").pack()
    ttk.Label(header_frame, text="Analyze stocks with customizable charts and indicators", 
             font=("Arial", 11)).pack(pady=5)
    
    # Create content section with two columns
    content_frame = ttk.Frame(main_frame)
    content_frame.pack(fill="both", expand=True)
    
    # Left column for controls (1/3 width)
    left_frame = ttk.Frame(content_frame)
    left_frame.pack(side="left", fill="y", padx=(0, 10), anchor="n", width=300)
    
    # Right column for information display (2/3 width)
    right_frame = ttk.Frame(content_frame)
    right_frame.pack(side="right", fill="both", expand=True, anchor="n")
    
    # ===== LEFT COLUMN CONTENT =====
    
    # Stock Selection Card
    selection_frame = ttk.LabelFrame(left_frame, text="Stock Selection", padding="10")
    selection_frame.pack(fill="x", pady=(0, 15))
    
    # Category selection
    ttk.Label(selection_frame, text="Category:", style="Card.TLabel").pack(anchor="w", pady=(0, 5))
    category_var = tk.StringVar(value="All")
    categories = ["All"] + list(stock_categories.keys())
    category_dropdown = ttk.Combobox(selection_frame, textvariable=category_var, values=categories, state="readonly", width=25)
    category_dropdown.pack(fill="x", pady=(0, 10))
    
    # Ticker selection
    ttk.Label(selection_frame, text="Ticker:", style="Card.TLabel").pack(anchor="w", pady=(0, 5))
    ticker_var = tk.StringVar(value=all_tickers[0] if all_tickers else "")
    ticker_dropdown = ttk.Combobox(selection_frame, textvariable=ticker_var, values=all_tickers, state="readonly", width=25)
    ticker_dropdown.pack(fill="x", pady=(0, 10))
    
    # Update button
    update_button = ttk.Button(selection_frame, text="Update Stock Information", style="Primary.TButton")
    update_button.pack(fill="x", pady=(5, 0))
    
    # Chart Options Card
    options_frame = ttk.LabelFrame(left_frame, text="Chart Options", padding="10")
    options_frame.pack(fill="x", pady=(0, 15))
    
    # Chart type
    ttk.Label(options_frame, text="Chart Type:", style="Card.TLabel").pack(anchor="w", pady=(0, 5))
    chart_type_var = tk.StringVar(value=list(chart_types.keys())[0])
    chart_type_dropdown = ttk.Combobox(options_frame, textvariable=chart_type_var, 
                                     values=list(chart_types.values()), state="readonly", width=25)
    chart_type_dropdown.pack(fill="x", pady=(0, 10))
    
    # Time period
    ttk.Label(options_frame, text="Period:", style="Card.TLabel").pack(anchor="w", pady=(0, 5))
    period_var = tk.StringVar(value=list(period_options.values())[5])  # Default to 1 Year
    period_dropdown = ttk.Combobox(options_frame, textvariable=period_var, 
                                 values=list(period_options.values()), state="readonly", width=25)
    period_dropdown.pack(fill="x", pady=(0, 10))
    
    # Interval
    ttk.Label(options_frame, text="Interval:", style="Card.TLabel").pack(anchor="w", pady=(0, 5))
    interval_var = tk.StringVar(value=list(interval_options.values())[5])  # Default to 1 Day
    interval_dropdown = ttk.Combobox(options_frame, textvariable=interval_var, 
                                   values=list(interval_options.values()), state="readonly", width=25)
    interval_dropdown.pack(fill="x", pady=(0, 10))
    
    # Technical Indicators Card
    indicators_frame = ttk.LabelFrame(left_frame, text="Technical Indicators", padding="10")
    indicators_frame.pack(fill="x", pady=(0, 15))
    
    # Add indicator checkboxes
    indicator_vars = []
    for indicator_name, indicator_code in chart_indicators:
        var = tk.BooleanVar(value=False)
        indicator_vars.append((var, indicator_code))
        cb = ttk.Checkbutton(indicators_frame, text=indicator_name, variable=var, style="TCheckbutton")
        cb.pack(anchor="w", pady=2)
    
    # ===== RIGHT COLUMN CONTENT =====
    
    # Stock Info Card
    info_frame = ttk.LabelFrame(right_frame, text="Stock Information", padding="15")
    info_frame.pack(fill="x", pady=(0, 15))
    
    # Ticker and exchange info
    ticker_label = ttk.Label(info_frame, text="Select a stock to view information", 
                           font=("Arial", 14, "bold"), style="Card.TLabel")
    ticker_label.pack(anchor="w")
    
    # Price container
    price_frame = ttk.Frame(info_frame, style="Card.TFrame")
    price_frame.pack(fill="x", pady=10)
    
    # Current price and change
    price_label = ttk.Label(price_frame, text="--", font=("Arial", 24, "bold"), style="Card.TLabel")
    price_label.pack(side="left")
    
    change_frame = ttk.Frame(price_frame, style="Card.TFrame")
    change_frame.pack(side="left", padx=15)
    change_label = ttk.Label(change_frame, text="-- (--)", font=("Arial", 14), foreground="#888888", style="Card.TLabel")
    change_label.pack()
    
    # Last updated time
    update_time_label = ttk.Label(info_frame, text="", font=("Arial", 9), foreground="#888888", style="Card.TLabel")
    update_time_label.pack(anchor="w", pady=(5, 0))
    
    # Chart Viewer Section
    chart_frame = ttk.LabelFrame(right_frame, text="Chart Options", padding="15")
    chart_frame.pack(fill="both", expand=True)
    
    # Instruction label
    instruction_label = ttk.Label(chart_frame, 
                               text="Click on one of the options below to view charts:", 
                               style="Card.TLabel")
    instruction_label.pack(anchor="w", pady=(0, 10))
    
    # Chart provider buttons container
    providers_frame = ttk.Frame(chart_frame, style="Card.TFrame")
    providers_frame.pack(fill="x", pady=10)
    
    # Create buttons for each chart provider
    provider_buttons = {}
    for provider in ['TradingView', 'Yahoo Finance', 'Google Finance', 'MarketWatch', 'Investing.com']:
        btn = ttk.Button(providers_frame, text=provider)
        btn.pack(side="left", padx=5, pady=5)
        provider_buttons[provider] = btn
    
    # Status bar at the bottom
    status_frame = ttk.Frame(main_frame, style="Card.TFrame")
    status_frame.pack(fill="x", pady=(10, 0))
    status_label = ttk.Label(status_frame, text="Ready", foreground="#888888", style="Card.TLabel")
    status_label.pack(side="left")
    
    # ===== FUNCTIONS =====
    
    # Function to update ticker options based on selected category
    def update_tickers(*args):
        category = category_var.get()
        tickers = all_tickers
        
        if category != "All":
            tickers = stock_categories.get(category, [])
        
        ticker_dropdown['values'] = tickers
        if tickers:
            ticker_var.set(tickers[0])
    
    # Function to update stock info
    def update_stock_info():
        ticker = ticker_var.get()
        status_label.config(text=f"Loading data for {ticker}...")
        ticker_label.config(text=f"Loading {ticker}...")
        
        # Update provider buttons with current ticker
        update_provider_buttons(ticker)
        
        # Fetch data
        fetch_stock_data(ticker, handle_stock_data)
    
    # Function to handle stock data response
    def handle_stock_data(data, error):
        if error:
            status_label.config(text=f"Error: {error}")
            ticker_label.config(text=f"Error loading data")
            return
        
        try:
            ticker = ticker_var.get()
            
            # Extract relevant information
            meta = data.get('chart', {}).get('result', [{}])[0].get('meta', {})
            current_price = meta.get('regularMarketPrice', 'N/A')
            previous_close = meta.get('previousClose', 'N/A')
            currency = meta.get('currency', 'USD')
            exchange = meta.get('exchangeName', 'N/A')
            
            # Update ticker label
            ticker_label.config(text=f"{ticker} - {exchange}")
            
            # Update price
            price_label.config(text=f"{current_price} {currency}")
            
            # Calculate price change
            if current_price != 'N/A' and previous_close != 'N/A':
                price_change = current_price - previous_close
                price_change_pct = (price_change / previous_close) * 100
                change_color = "#28a745" if price_change >= 0 else "#dc3545"
                change_sign = "+" if price_change >= 0 else ""
                change_text = f"{change_sign}{price_change:.2f} ({change_sign}{price_change_pct:.2f}%)"
                change_label.config(text=change_text, foreground=change_color)
            else:
                change_label.config(text="N/A", foreground="#888888")
            
            # Update last updated time
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            update_time_label.config(text=f"Last updated: {current_time}")
            
            # Update status
            status_label.config(text=f"Data loaded for {ticker}")
            
        except Exception as e:
            status_label.config(text=f"Error processing data: {str(e)}")
    
    # Function to update provider buttons
    def update_provider_buttons(ticker):
        urls = get_alternative_chart_urls(ticker)
        
        for provider, button in provider_buttons.items():
            if provider in urls:
                url = urls[provider]
                button.config(command=lambda u=url: webbrowser.open(u))
    
    # Function to open chart in browser
    def open_chart(provider):
        ticker = ticker_var.get()
        urls = get_alternative_chart_urls(ticker)
        url = urls.get(provider, urls.get('Yahoo Finance'))
        
        webbrowser.open(url)
        status_label.config(text=f"Opened {provider} chart for {ticker}")
    
    # Connect signals
    category_var.trace("w", update_tickers)
    update_button.config(command=update_stock_info)
    
    # Initialize UI
    update_tickers()
    update_stock_info()
    
    return root

# Main entry point
if __name__ == "__main__":
    app = create_enhanced_ui()
    app.mainloop()
