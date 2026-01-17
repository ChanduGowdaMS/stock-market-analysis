# Stock Market Analysis Dashboard

A Python-based dashboard for stock market analysis using Dash framework.

## Features

- Real-time stock data fetching using Yahoo Finance API
- Multiple visualization options:
  - Line charts
  - Bar graphs
  - Candlestick charts
  - Moving averages
  - Prediction visualizations
- Interactive UI with customization options

## Installation

1. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

2. Run the application:
   ```
   python app.py
   ```

3. Open your browser and navigate to `http://127.0.0.1:8050/`

## Project Structure

- `app.py`: Main application file
- `data_fetcher.py`: Module for fetching real-time stock data
- `charts/`: Directory containing different chart components
  - `line_chart.py`: Line chart visualizations
  - `bar_chart.py`: Bar chart visualizations
  - `candlestick.py`: Candlestick chart visualizations
  - `moving_average.py`: Moving average visualizations
  - `prediction.py`: Prediction visualizations
- `assets/`: CSS and other static assets
