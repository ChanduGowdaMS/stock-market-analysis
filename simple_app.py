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

# Flatten the list for the full ticker dropdown
all_tickers = []
for category, tickers in stock_categories.items():
    all_tickers.extend(tickers)
all_tickers = sorted(list(set(all_tickers)))  # Remove duplicates

# Define time periods
period_options = {
    '1 Day': '1d',
    '5 Days': '5d',
    '1 Month': '1mo',
    '3 Months': '3mo',
    '6 Months': '6mo',
    '1 Year': '1y',
    '2 Years': '2y',
    '5 Years': '5y',
    'Max': 'max'
}

# Define intervals
interval_options = {
    '1 Minute': '1m',
    '2 Minutes': '2m',
    '5 Minutes': '5m',
    '15 Minutes': '15m',
    '30 Minutes': '30m',
    '60 Minutes': '60m',
    '90 Minutes': '90m',
    '1 Day': '1d',
    '5 Days': '5d',
    '1 Week': '1wk',
    '1 Month': '1mo',
    '3 Months': '3mo'
}

# Define chart types
chart_types = {
    'Line Chart': 'line',
    'Candlestick Chart': 'candle',
    'Area Chart': 'area',
    'Bar Chart': 'bar'
}

# Define chart indicators
chart_indicators = [
    ('Moving Average', 'ma'),
    ('Exponential Moving Average', 'ema'),
    ('MACD', 'macd'),
    ('RSI', 'rsi'),
    ('Bollinger Bands', 'bb')
]

# Function to fetch stock data in the background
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

# Function to open Yahoo Finance chart in browser
def open_chart():
    ticker = ticker_var.get()
    period = period_map[period_var.get()]
    interval = interval_map[interval_var.get()]
    chart_type = chart_type_map[chart_type_var.get()]
    
    # Get the selected indicators
    indicators = []
    for i, (indicator_var, _) in enumerate(indicator_checkboxes):
        if indicator_var.get():
            indicators.append(chart_indicators[i][1])
    
    # Base URL for Yahoo Finance
    base_url = f"https://finance.yahoo.com/chart/{ticker}"
    
    # Add params for time interval and chart type
    params = {
        "range": period,
        "interval": interval,
        "indicators": ",".join(indicators if indicators else ["close"]),
        "includeTimestamps": "true",
        "includePrePost": "true"
    }
    
    if chart_type != "line":
        params["type"] = chart_type
    
    # Build the URL with parameters
    url = f"{base_url}?{urllib.parse.urlencode(params)}"
    
    # Open URL in default browser
    webbrowser.open(url)
    status_label.config(text=f"Opened {ticker} chart in browser")

# Function to update stock info when ticker changes
def update_stock_info(event=None):
    ticker = ticker_var.get()
    info_label.config(text=f"Loading data for {ticker}...")
    
    # Clear previous info
    for widget in info_frame.winfo_children():
        if widget != info_label:
            widget.destroy()
    
    # Fetch stock data
    fetch_stock_data(ticker, handle_stock_data)

# Callback function to handle stock data
def handle_stock_data(data, error):
    if error:
        info_label.config(text=f"Error: {error}")
        return
    
    try:
        ticker = ticker_var.get()
        
        # Extract relevant information
        meta = data.get('chart', {}).get('result', [{}])[0].get('meta', {})
        current_price = meta.get('regularMarketPrice', 'N/A')
        previous_close = meta.get('previousClose', 'N/A')
        currency = meta.get('currency', 'USD')
        exchange = meta.get('exchangeName', 'N/A')
        
        # Calculate price change
        if current_price != 'N/A' and previous_close != 'N/A':
            price_change = current_price - previous_close
            price_change_pct = (price_change / previous_close) * 100
            change_color = "green" if price_change >= 0 else "red"
            change_sign = "+" if price_change >= 0 else ""
            change_text = f"{change_sign}{price_change:.2f} ({change_sign}{price_change_pct:.2f}%)"
        else:
            change_text = "N/A"
            change_color = "black"
        
        # Update info label
        info_label.config(text=f"{ticker} - {exchange}")
        
        # Add price info
        price_frame = ttk.Frame(info_frame)
        price_frame.pack(pady=5, fill="x")
        
        ttk.Label(price_frame, text="Current Price:", font=("Arial", 12)).pack(side="left")
        ttk.Label(price_frame, text=f"{current_price} {currency}", font=("Arial", 12, "bold")).pack(side="left", padx=5)
        change_label = ttk.Label(price_frame, text=change_text, font=("Arial", 12))
        change_label.pack(side="left", padx=5)
        change_label.config(foreground=change_color)
        
        # Add last updated time
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ttk.Label(info_frame, text=f"Last updated: {timestamp}", font=("Arial", 9)).pack(pady=5)
        
        # Enable the view button
        view_button.config(state="normal")
        
    except Exception as e:
        info_label.config(text=f"Error processing data: {str(e)}")

# Function to handle category selection
def on_category_change(event):
    category = category_var.get()
    if category == "All":
        ticker_dropdown['values'] = all_tickers
    else:
        ticker_dropdown['values'] = stock_categories.get(category, [])
    
    # Select the first ticker in the list if available
    if ticker_dropdown['values']:
        ticker_var.set(ticker_dropdown['values'][0])
        update_stock_info()
    
# Create main window
root = tk.Tk()
root.title("Advanced Stock Market Analysis")
root.geometry("800x700")
root.configure(bg="#f5f5f5")

# Configure styles
style = ttk.Style()
style.theme_use("clam")  # Use clam theme for better look
style.configure("TFrame", background="#f5f5f5")
style.configure("TLabel", background="#f5f5f5", font=("Arial", 11))
style.configure("TButton", font=("Arial", 11))
style.configure("TCheckbutton", background="#f5f5f5", font=("Arial", 11))
style.configure("TCombobox", padding=3, font=("Arial", 11))
style.configure("Header.TLabel", font=("Arial", 16, "bold"))

# Create main frame
main_frame = ttk.Frame(root, padding="20 20 20 20")
main_frame.pack(fill="both", expand=True)

# Create header
header_frame = ttk.Frame(main_frame)
header_frame.pack(fill="x", pady=(0, 20))

title_label = ttk.Label(header_frame, text="Advanced Stock Market Analysis", style="Header.TLabel")
title_label.pack()
subtitle_label = ttk.Label(header_frame, text="Analyze stocks with customizable charts and indicators")
subtitle_label.pack(pady=5)

# Create stock selection frame
selection_frame = ttk.LabelFrame(main_frame, text="Stock Selection", padding="10 10 10 10")
selection_frame.pack(fill="x", pady=(0, 20))

# Category selection
ttk.Label(selection_frame, text="Category:").grid(row=0, column=0, sticky="w", pady=5)
category_var = tk.StringVar(value="All")
categories = ["All"] + list(stock_categories.keys())
category_dropdown = ttk.Combobox(selection_frame, textvariable=category_var, values=categories, state="readonly", width=20)
category_dropdown.grid(row=0, column=1, sticky="w", pady=5, padx=5)
category_dropdown.bind("<<ComboboxSelected>>", on_category_change)

# Ticker selection
ttk.Label(selection_frame, text="Ticker:").grid(row=0, column=2, sticky="w", pady=5, padx=(20, 0))
ticker_var = tk.StringVar(value=all_tickers[0] if all_tickers else "")
ticker_dropdown = ttk.Combobox(selection_frame, textvariable=ticker_var, values=all_tickers, state="readonly", width=15)
ticker_dropdown.grid(row=0, column=3, sticky="w", pady=5, padx=5)
ticker_dropdown.bind("<<ComboboxSelected>>", update_stock_info)

# Create stock info frame
info_frame = ttk.LabelFrame(main_frame, text="Stock Information", padding="10 10 10 10")
info_frame.pack(fill="x", pady=(0, 20))

# Add placeholder for stock info
info_label = ttk.Label(info_frame, text="Select a stock to view information", font=("Arial", 12, "bold"))
info_label.pack(pady=10)

# Create chart options frame
options_frame = ttk.LabelFrame(main_frame, text="Chart Options", padding="10 10 10 10")
options_frame.pack(fill="x", pady=(0, 20))

# Chart type
ttk.Label(options_frame, text="Chart Type:").grid(row=0, column=0, sticky="w", pady=5)
chart_type_var = tk.StringVar(value=list(chart_types.keys())[0])
chart_type_map = chart_types
chart_type_dropdown = ttk.Combobox(options_frame, textvariable=chart_type_var, values=list(chart_types.keys()), state="readonly", width=15)
chart_type_dropdown.grid(row=0, column=1, sticky="w", pady=5, padx=5)

# Time period
ttk.Label(options_frame, text="Period:").grid(row=0, column=2, sticky="w", pady=5, padx=(20, 0))
period_var = tk.StringVar(value=list(period_options.keys())[5])  # Default to 1 Year
period_map = period_options
period_dropdown = ttk.Combobox(options_frame, textvariable=period_var, values=list(period_options.keys()), state="readonly", width=15)
period_dropdown.grid(row=0, column=3, sticky="w", pady=5, padx=5)

# Interval
ttk.Label(options_frame, text="Interval:").grid(row=1, column=0, sticky="w", pady=5)
interval_var = tk.StringVar(value=list(interval_options.keys())[7])  # Default to 1 Day
interval_map = interval_options
interval_dropdown = ttk.Combobox(options_frame, textvariable=interval_var, values=list(interval_options.keys()), state="readonly", width=15)
interval_dropdown.grid(row=1, column=1, sticky="w", pady=5, padx=5)

# Indicators frame
indicators_frame = ttk.LabelFrame(main_frame, text="Indicators", padding="10 10 10 10")
indicators_frame.pack(fill="x", pady=(0, 20))

# Add checkboxes for indicators
indicator_checkboxes = []
for i, (indicator_name, _) in enumerate(chart_indicators):
    indicator_var = tk.BooleanVar(value=False)
    checkbox = ttk.Checkbutton(indicators_frame, text=indicator_name, variable=indicator_var)
    row, col = divmod(i, 3)
    checkbox.grid(row=row, column=col, sticky="w", padx=10, pady=5)
    indicator_checkboxes.append((indicator_var, checkbox))

# Action buttons frame
buttons_frame = ttk.Frame(main_frame)
buttons_frame.pack(fill="x", pady=(0, 10))

# View chart button
view_button = ttk.Button(buttons_frame, text="View Chart", command=open_chart, state="disabled")
view_button.pack(side="left", padx=5)

# Refresh button
refresh_button = ttk.Button(buttons_frame, text="Refresh Data", command=update_stock_info)
refresh_button.pack(side="left", padx=5)

# Status label
status_frame = ttk.Frame(main_frame)
status_frame.pack(fill="x", pady=10)
status_label = ttk.Label(status_frame, text="Ready")
status_label.pack(side="left")

# Initial update
update_stock_info()

# Run the application
if __name__ == "__main__":
    root.mainloop()
