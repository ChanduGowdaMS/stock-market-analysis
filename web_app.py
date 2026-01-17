import http.server
import socketserver
import webbrowser
import json
import urllib.request
import urllib.parse
from datetime import datetime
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
indicators = {
    'ma': 'Moving Average',
    'ema': 'Exponential Moving Average',
    'macd': 'MACD',
    'rsi': 'RSI',
    'bb': 'Bollinger Bands'
}

# Global state to track the current ticker
current_ticker = 'AAPL'
current_ticker_data = None

# Function to fetch stock data
def fetch_stock_data(ticker):
    try:
        # Construct a URL to Yahoo Finance API (public data)
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range=1mo"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        response = urllib.request.urlopen(req)
        data = json.loads(response.read().decode())
        return data
    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")
        return None

# Function to create a Yahoo Finance chart URL
def create_chart_url(ticker, period='1y', interval='1d', chart_type='line', selected_indicators=None):
    if selected_indicators is None:
        selected_indicators = []
    
    # Base URL for Yahoo Finance
    base_url = f"https://finance.yahoo.com/chart/{ticker}"
    
    # Add params for time interval and chart type
    params = {
        "range": period,
        "interval": interval,
        "indicators": ",".join(selected_indicators if selected_indicators else ["close"]),
        "includeTimestamps": "true",
        "includePrePost": "true"
    }
    
    if chart_type != "line":
        params["type"] = chart_type
    
    # Build the URL with parameters
    return f"{base_url}?{urllib.parse.urlencode(params)}"

# Create the HTML for the main page
def create_html():
    # Get data for the current ticker
    global current_ticker_data
    current_ticker_data = fetch_stock_data(current_ticker)
    
    # Extract relevant information
    meta = {}
    current_price = "N/A"
    previous_close = "N/A"
    currency = "USD"
    exchange = "N/A"
    price_change = 0
    price_change_pct = 0
    change_color = "secondary"
    change_text = "N/A"
    
    if current_ticker_data:
        meta = current_ticker_data.get('chart', {}).get('result', [{}])[0].get('meta', {})
        current_price = meta.get('regularMarketPrice', 'N/A')
        previous_close = meta.get('previousClose', 'N/A')
        currency = meta.get('currency', 'USD')
        exchange = meta.get('exchangeName', 'N/A')
        
        # Calculate price change
        if current_price != 'N/A' and previous_close != 'N/A':
            price_change = current_price - previous_close
            price_change_pct = (price_change / previous_close) * 100
            change_color = "success" if price_change >= 0 else "danger"
            change_sign = "+" if price_change >= 0 else ""
            change_text = f"{change_sign}{price_change:.2f} ({change_sign}{price_change_pct:.2f}%)"
    
    # Create HTML for category dropdowns
    category_options = ''
    for category in ['All'] + list(stock_categories.keys()):
        category_options += f'<option value="{category}">{category}</option>'
    
    # Create HTML for ticker dropdowns
    ticker_options = ''
    for ticker in all_tickers:
        selected = 'selected' if ticker == current_ticker else ''
        ticker_options += f'<option value="{ticker}" {selected}>{ticker}</option>'
    
    # Create HTML for period options
    period_options_html = ''
    for value, label in period_options.items():
        period_options_html += f'<option value="{value}">{label}</option>'
    
    # Create HTML for interval options
    interval_options_html = ''
    for value, label in interval_options.items():
        interval_options_html += f'<option value="{value}">{label}</option>'
    
    # Create HTML for chart type options
    chart_type_options = ''
    for value, label in chart_types.items():
        chart_type_options += f'<option value="{value}">{label}</option>'
    
    # Create HTML for indicator checkboxes
    indicator_checkboxes = ''
    for value, label in indicators.items():
        indicator_checkboxes += f'''
        <div class="form-check form-check-inline">
            <input class="form-check-input" type="checkbox" id="indicator_{value}" value="{value}">
            <label class="form-check-label" for="indicator_{value}">{label}</label>
        </div>
        '''
    
    # Format the current time
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Add a yahoo finance chart iframe
    chart_url = create_chart_url(current_ticker)
    
    # Create the HTML
    html = f'''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Stock Market Analysis</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/css/bootstrap.min.css" rel="stylesheet">
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.8.1/font/bootstrap-icons.css">
        <style>
            body {{ padding-top: 20px; background-color: #f8f9fa; }}
            .stock-card {{ transition: all 0.3s ease; }}
            .stock-card:hover {{ transform: translateY(-5px); box-shadow: 0 10px 20px rgba(0,0,0,0.1); }}
            .chart-container {{ min-height: 500px; overflow: hidden; border-radius: 10px; }}
            .bg-light-gray {{ background-color: #f0f2f5; }}
            .indicator-section {{ background-color: white; border-radius: 10px; padding: 15px; margin-bottom: 20px; }}
            .form-label {{ font-weight: 600; }}
        </style>
    </head>
    <body>
        <div class="container">
            <header class="mb-4 text-center">
                <h1 class="display-4">Stock Market Analysis Dashboard</h1>
                <p class="lead">Analyze stocks with customizable charts and indicators</p>
            </header>
            
            <div class="row">
                <!-- Sidebar -->
                <div class="col-lg-4 mb-4">
                    <!-- Stock Selection -->
                    <div class="card mb-4 shadow-sm">
                        <div class="card-header bg-primary text-white">
                            <h5 class="mb-0"><i class="bi bi-search me-2"></i>Stock Selection</h5>
                        </div>
                        <div class="card-body">
                            <form id="stock-form" method="GET" action="/update">
                                <div class="mb-3">
                                    <label for="category" class="form-label">Category:</label>
                                    <select class="form-select" id="category" name="category" onchange="updateTickers()">
                                        {category_options}
                                    </select>
                                </div>
                                <div class="mb-3">
                                    <label for="ticker" class="form-label">Ticker:</label>
                                    <select class="form-select" id="ticker" name="ticker">
                                        {ticker_options}
                                    </select>
                                </div>
                                <button type="submit" class="btn btn-primary w-100">Update Stock</button>
                            </form>
                        </div>
                    </div>
                    
                    <!-- Stock Info -->
                    <div class="card mb-4 shadow-sm stock-card">
                        <div class="card-header bg-info text-white">
                            <h5 class="mb-0"><i class="bi bi-info-circle me-2"></i>Stock Information</h5>
                        </div>
                        <div class="card-body">
                            <h4 class="card-title">{current_ticker} - {exchange}</h4>
                            <div class="d-flex align-items-center my-3">
                                <h3 class="me-3 mb-0">{current_price} {currency}</h3>
                                <span class="badge bg-{change_color} p-2">{change_text}</span>
                            </div>
                            <p class="card-text text-muted">Last updated: {current_time}</p>
                        </div>
                    </div>
                    
                    <!-- Chart Options -->
                    <div class="card mb-4 shadow-sm">
                        <div class="card-header bg-success text-white">
                            <h5 class="mb-0"><i class="bi bi-sliders me-2"></i>Chart Options</h5>
                        </div>
                        <div class="card-body">
                            <form id="chart-form" method="GET" action="/view_chart" target="_blank">
                                <input type="hidden" name="ticker" value="{current_ticker}">
                                <div class="mb-3">
                                    <label for="chart_type" class="form-label">Chart Type:</label>
                                    <select class="form-select" id="chart_type" name="chart_type">
                                        {chart_type_options}
                                    </select>
                                </div>
                                <div class="row">
                                    <div class="col-md-6">
                                        <div class="mb-3">
                                            <label for="period" class="form-label">Period:</label>
                                            <select class="form-select" id="period" name="period">
                                                {period_options_html}
                                            </select>
                                        </div>
                                    </div>
                                    <div class="col-md-6">
                                        <div class="mb-3">
                                            <label for="interval" class="form-label">Interval:</label>
                                            <select class="form-select" id="interval" name="interval">
                                                {interval_options_html}
                                            </select>
                                        </div>
                                    </div>
                                </div>
                                
                                <div class="indicator-section mt-3">
                                    <label class="form-label d-block">Technical Indicators:</label>
                                    {indicator_checkboxes}
                                </div>
                                
                                <button type="submit" class="btn btn-success w-100 mt-3">
                                    <i class="bi bi-graph-up me-2"></i>View Chart
                                </button>
                            </form>
                        </div>
                    </div>
                </div>
                
                <!-- Main Content -->
                <div class="col-lg-8">
                    <div class="card shadow">
                        <div class="card-header bg-dark text-white d-flex justify-content-between align-items-center">
                            <h5 class="mb-0"><i class="bi bi-bar-chart-line me-2"></i>Chart Preview</h5>
                            <a href="{chart_url}" target="_blank" class="btn btn-sm btn-outline-light">
                                <i class="bi bi-arrows-fullscreen"></i> Full Screen
                            </a>
                        </div>
                        <div class="card-body p-0 chart-container">
                            <div class="text-center p-5">
                                <div class="p-3 mb-4 bg-light-gray rounded">
                                    <h5>Yahoo Finance does not allow embedding charts directly</h5>
                                    <p class="mb-4">Due to security restrictions, Yahoo Finance charts cannot be embedded in iframes.</p>
                                    <a href="{chart_url}" target="_blank" class="btn btn-primary btn-lg">
                                        <i class="bi bi-graph-up me-2"></i> View Chart on Yahoo Finance
                                    </a>
                                </div>
                                <div class="mt-4">
                                    <p><strong>Ticker:</strong> {current_ticker}</p>
                                    <p><strong>Current Price:</strong> {current_price} {currency}</p>
                                    <p><strong>Change:</strong> <span class="text-{change_color}">{change_text}</span></p>
                                    <p><strong>Exchange:</strong> {exchange}</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <footer class="mt-5 mb-3 text-center text-muted">
                <p>Data provided by Yahoo Finance API | Stock Market Analysis Dashboard © 2025</p>
            </footer>
        </div>
        
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/js/bootstrap.bundle.min.js"></script>
        <script>
            // Function to update ticker options based on selected category
            function updateTickers() {{
                const category = document.getElementById('category').value;
                const tickerSelect = document.getElementById('ticker');
                tickerSelect.innerHTML = '';
                
                let tickers = [];
                if (category === 'All') {{
                    tickers = {json.dumps(all_tickers)};
                }} else {{
                    const categories = {json.dumps(stock_categories)};
                    tickers = categories[category] || [];
                }}
                
                tickers.forEach(ticker => {{
                    const option = document.createElement('option');
                    option.value = ticker;
                    option.textContent = ticker;
                    tickerSelect.appendChild(option);
                }});
            }}
            
            // Update chart form when submitting
            document.getElementById('chart-form').addEventListener('submit', function(e) {{
                // Add selected indicators to form
                const indicators = [];
                document.querySelectorAll('[id^="indicator_"]').forEach(checkbox => {{
                    if (checkbox.checked) {{
                        indicators.push(checkbox.value);
                    }}
                }});
                
                // Add indicators as a hidden field
                const indicatorsInput = document.createElement('input');
                indicatorsInput.type = 'hidden';
                indicatorsInput.name = 'indicators';
                indicatorsInput.value = indicators.join(',');
                this.appendChild(indicatorsInput);
            }});
        </script>
    </body>
    </html>
    '''
    
    return html

# Custom request handler for our web server
class StockHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        global current_ticker
        
        # Parse the URL
        parsed_path = urllib.parse.urlparse(self.path)
        params = dict(urllib.parse.parse_qsl(parsed_path.query))
        
        # Handle root path - show the dashboard
        if parsed_path.path == "/":
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            
            # Generate the HTML
            html = create_html()
            self.wfile.write(html.encode())
            return
        
        # Handle update request - update the ticker and redirect to root
        elif parsed_path.path == "/update":
            if "ticker" in params:
                current_ticker = params["ticker"]
            
            # Redirect to the root path
            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()
            return
        
        # Handle view_chart request - redirect to Yahoo Finance
        elif parsed_path.path == "/view_chart":
            ticker = params.get("ticker", current_ticker)
            period = params.get("period", "1y")
            interval = params.get("interval", "1d")
            chart_type = params.get("chart_type", "line")
            indicators = params.get("indicators", "").split(",") if params.get("indicators") else []
            
            # Create the Yahoo Finance URL
            chart_url = create_chart_url(ticker, period, interval, chart_type, indicators)
            
            # Redirect to Yahoo Finance
            self.send_response(302)
            self.send_header("Location", chart_url)
            self.end_headers()
            return
        
        # Handle other requests using the default handler
        else:
            return http.server.SimpleHTTPRequestHandler.do_GET(self)

# Start the web server
def run_server(start_port=8080, max_attempts=10):
    handler = StockHandler
    port = start_port
    
    # Try multiple ports if the default is in use
    for attempt in range(max_attempts):
        try:
            with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
                print(f"Server started at http://127.0.0.1:{port}")
                # Open the browser automatically
                webbrowser.open(f"http://127.0.0.1:{port}")
                # Serve until interrupted
                try:
                    httpd.serve_forever()
                except KeyboardInterrupt:
                    print("Server stopped.")
                break
        except OSError as e:
            if e.errno == 10048:  # Port already in use
                print(f"Port {port} is already in use, trying port {port + 1}")
                port += 1
                if attempt == max_attempts - 1:
                    print(f"Could not find an available port after {max_attempts} attempts.")
                    print("Please close any running instances of this application and try again.")
                    return
            else:
                # Re-raise if it's a different error
                raise

# Main entry point
if __name__ == "__main__":
    run_server()
