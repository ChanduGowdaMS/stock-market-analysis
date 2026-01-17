import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


class DataFetcher:
    """
    Class for fetching real-time stock data using Yahoo Finance API.
    """
    
    def __init__(self):
        self.default_period = "1y"
        self.default_interval = "1d"
    
    def get_stock_data(self, ticker, period=None, interval=None):
        """
        Fetch stock data for a given ticker symbol.
        
        Args:
            ticker (str): Stock ticker symbol (e.g., 'AAPL', 'MSFT')
            period (str, optional): Time period to fetch. Defaults to self.default_period.
            interval (str, optional): Data interval. Defaults to self.default_interval.
            
        Returns:
            pd.DataFrame: DataFrame containing stock data.
        """
        if period is None:
            period = self.default_period
        if interval is None:
            interval = self.default_interval
            
        try:
            stock = yf.Ticker(ticker)
            data = stock.history(period=period, interval=interval)
            
            # Reset index to make Date a column
            data = data.reset_index()
            
            # Ensure all required columns exist
            if 'Date' not in data.columns and 'Datetime' in data.columns:
                data = data.rename(columns={'Datetime': 'Date'})
                
            return data
        except Exception as e:
            print(f"Error fetching data for {ticker}: {e}")
            return pd.DataFrame()
    
    def get_available_tickers(self):
        """
        Returns a list of popular stock tickers for demonstration purposes.
        
        Returns:
            list: List of stock ticker symbols.
        """
        return [
            'AAPL', 'MSFT', 'AMZN', 'GOOGL', 'META', 'TSLA', 'NVDA', 'JPM',
            'V', 'WMT', 'DIS', 'NFLX', 'INTC', 'AMD', 'BA', 'PYPL', 'UBER',
            'SBUX', 'NKE', 'KO', 'PEP', 'MCD', 'IBM', 'T', 'VZ', 'CSCO'
        ]
    
    def get_stock_info(self, ticker):
        """
        Fetch basic information about a stock.
        
        Args:
            ticker (str): Stock ticker symbol (e.g., 'AAPL', 'MSFT')
            
        Returns:
            dict: Dictionary containing stock information.
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Extract relevant information
            relevant_info = {
                'name': info.get('shortName', 'N/A'),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 'N/A'),
                'current_price': info.get('currentPrice', 'N/A'),
                'target_price': info.get('targetMeanPrice', 'N/A'),
                'recommendation': info.get('recommendationKey', 'N/A'),
            }
            
            return relevant_info
        except Exception as e:
            print(f"Error fetching info for {ticker}: {e}")
            return {}
