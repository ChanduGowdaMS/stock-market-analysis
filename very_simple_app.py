import tkinter as tk
from tkinter import ttk
import webbrowser

# Define available stock tickers
available_tickers = [
    # US Stocks
    'AAPL', 'MSFT', 'AMZN', 'GOOGL', 'META', 'TSLA', 'NVDA', 'JPM',
    'V', 'WMT', 'DIS', 'NFLX', 'INTC', 'AMD', 'BA', 'PYPL', 'UBER',
    # Indian Stocks (NSE)
    'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS',
    'HDFC.NS', 'HINDUNILVR.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'ITC.NS',
    'KOTAKBANK.NS', 'LT.NS', 'AXISBANK.NS', 'BAJFINANCE.NS', 'TATAMOTORS.NS',
    'MARUTI.NS', 'WIPRO.NS', 'ADANIENT.NS', 'ASIANPAINT.NS', 'SUNPHARMA.NS'
]

# Define time periods
period_options = [
    '1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max'
]

# Define chart types
chart_types = [
    'line', 'candle', 'area'
]

# Function to open Yahoo Finance chart in browser
def open_chart():
    ticker = ticker_var.get()
    period = period_var.get()
    chart_type = chart_type_var.get()
    
    # Build URL for Yahoo Finance chart
    base_url = f"https://finance.yahoo.com/chart/{ticker}"
    url = f"{base_url}?period1=0&period2=9999999999&interval=1d&indicators=MACD&includeTimestamps=true&includePrePost=true"
    
    # Open URL in default browser
    webbrowser.open(url)
    status_label.config(text=f"Opened {ticker} chart in browser")

# Create main window
root = tk.Tk()
root.title("Simple Stock Market Viewer")
root.geometry("500x400")
root.resizable(False, False)

# Configure style
style = ttk.Style()
style.configure("TLabel", font=("Arial", 12))
style.configure("TButton", font=("Arial", 12))
style.configure("TCombobox", font=("Arial", 12))

# Create header
header_frame = ttk.Frame(root, padding="20 20 20 20")
header_frame.pack(fill="x")

ttk.Label(header_frame, text="Simple Stock Market Viewer", font=("Arial", 18, "bold")).pack()
ttk.Label(header_frame, text="View stock charts using Yahoo Finance", font=("Arial", 12)).pack(pady=10)

# Create main content frame
content_frame = ttk.Frame(root, padding="20 10 20 10")
content_frame.pack(fill="both", expand=True)

# Ticker selection
ttk.Label(content_frame, text="Select Stock:").grid(row=0, column=0, sticky="w", pady=5)
ticker_var = tk.StringVar(value="AAPL")
ticker_combo = ttk.Combobox(content_frame, textvariable=ticker_var, values=available_tickers, state="readonly", width=15)
ticker_combo.grid(row=0, column=1, sticky="w", pady=5)

# Period selection
ttk.Label(content_frame, text="Select Period:").grid(row=1, column=0, sticky="w", pady=5)
period_var = tk.StringVar(value="1y")
period_combo = ttk.Combobox(content_frame, textvariable=period_var, values=period_options, state="readonly", width=15)
period_combo.grid(row=1, column=1, sticky="w", pady=5)

# Chart type selection
ttk.Label(content_frame, text="Chart Type:").grid(row=2, column=0, sticky="w", pady=5)
chart_type_var = tk.StringVar(value="line")
chart_type_combo = ttk.Combobox(content_frame, textvariable=chart_type_var, values=chart_types, state="readonly", width=15)
chart_type_combo.grid(row=2, column=1, sticky="w", pady=5)

# View button
view_button = ttk.Button(content_frame, text="View Chart", command=open_chart)
view_button.grid(row=3, column=0, columnspan=2, pady=20)

# Status label
status_label = ttk.Label(content_frame, text="")
status_label.grid(row=4, column=0, columnspan=2, pady=10)

# Footer
footer_frame = ttk.Frame(root, padding="20 10 20 20")
footer_frame.pack(fill="x")
ttk.Label(footer_frame, text="Data provided by Yahoo Finance", font=("Arial", 10)).pack()

# Run the application
if __name__ == "__main__":
    root.mainloop()
