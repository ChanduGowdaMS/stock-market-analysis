import dash
from dash import dcc, html, Input, Output, State, callback
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Import custom modules
from data_fetcher import DataFetcher
from charts.line_chart import create_line_chart, create_comparison_line_chart
from charts.bar_chart import create_volume_bar_chart, create_daily_returns_bar_chart
from charts.candlestick import create_candlestick_chart, create_hollow_candlestick_chart
from charts.moving_average import create_moving_average_chart, create_exponential_ma_chart
from charts.prediction import (
    create_linear_prediction_chart, 
    create_polynomial_prediction_chart, 
    create_prophet_prediction_chart
)

# Initialize the data fetcher
data_fetcher = DataFetcher()

# Get available tickers
available_tickers = data_fetcher.get_available_tickers()

# Initialize the Dash app with Bootstrap theme
app = dash.Dash(
    __name__, 
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}]
)
server = app.server
app.title = "Stock Market Analysis Dashboard"

# Create time period options
period_options = [
    {'label': '1 Day', 'value': '1d'},
    {'label': '5 Days', 'value': '5d'},
    {'label': '1 Month', 'value': '1mo'},
    {'label': '3 Months', 'value': '3mo'},
    {'label': '6 Months', 'value': '6mo'},
    {'label': '1 Year', 'value': '1y'},
    {'label': '2 Years', 'value': '2y'},
    {'label': '5 Years', 'value': '5y'},
    {'label': 'Maximum', 'value': 'max'}
]

# Create interval options
interval_options = [
    {'label': '1 Minute', 'value': '1m'},
    {'label': '5 Minutes', 'value': '5m'},
    {'label': '15 Minutes', 'value': '15m'},
    {'label': '30 Minutes', 'value': '30m'},
    {'label': '60 Minutes', 'value': '60m'},
    {'label': '1 Day', 'value': '1d'},
    {'label': '1 Week', 'value': '1wk'},
    {'label': '1 Month', 'value': '1mo'}
]

# Create chart type options
chart_type_options = [
    {'label': 'Line Chart', 'value': 'line'},
    {'label': 'Candlestick Chart', 'value': 'candlestick'},
    {'label': 'Hollow Candlestick Chart', 'value': 'hollow_candlestick'},
    {'label': 'Volume Bar Chart', 'value': 'volume_bar'},
    {'label': 'Daily Returns Bar Chart', 'value': 'daily_returns_bar'},
    {'label': 'Moving Averages', 'value': 'moving_averages'},
    {'label': 'Exponential Moving Averages', 'value': 'exponential_ma'},
    {'label': 'Linear Prediction', 'value': 'linear_prediction'},
    {'label': 'Polynomial Prediction', 'value': 'polynomial_prediction'},
    {'label': 'Prophet Prediction', 'value': 'prophet_prediction'}
]

# Define the layout of the application
app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H1("Stock Market Analysis Dashboard", className="text-center my-4"),
            html.P("Select stock tickers and visualization options to analyze market data", className="text-center mb-5")
        ])
    ]),
    
    dbc.Row([
        # Sidebar with controls
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Controls", className="text-center fw-bold"),
                dbc.CardBody([
                    html.H5("Stock Selection", className="card-title mb-3"),
                    dcc.Dropdown(
                        id="ticker-dropdown",
                        options=[{'label': ticker, 'value': ticker} for ticker in available_tickers],
                        value="AAPL",
                        clearable=False
                    ),
                    
                    html.Hr(),
                    
                    html.H5("Time Period", className="card-title mb-3 mt-4"),
                    dcc.Dropdown(
                        id="period-dropdown",
                        options=period_options,
                        value="1y",
                        clearable=False
                    ),
                    
                    html.H5("Interval", className="card-title mb-3 mt-4"),
                    dcc.Dropdown(
                        id="interval-dropdown",
                        options=interval_options,
                        value="1d",
                        clearable=False
                    ),
                    
                    html.Hr(),
                    
                    html.H5("Chart Type", className="card-title mb-3 mt-4"),
                    dcc.Dropdown(
                        id="chart-type-dropdown",
                        options=chart_type_options,
                        value="line",
                        clearable=False
                    ),
                    
                    # Additional options for specific chart types
                    html.Div([
                        html.H5("Moving Average Windows", className="card-title mb-3 mt-4"),
                        dcc.Input(
                            id="ma-windows-input",
                            type="text",
                            placeholder="20,50,200",
                            value="20,50,200",
                            className="form-control"
                        )
                    ], id="ma-options", style={'display': 'none'}),
                    
                    html.Div([
                        html.H5("Prediction Days", className="card-title mb-3 mt-4"),
                        dcc.Input(
                            id="prediction-days-input",
                            type="number",
                            min=1,
                            max=365,
                            value=30,
                            className="form-control"
                        ),
                        html.H5("Polynomial Degree", className="card-title mb-3 mt-4"),
                        dcc.Input(
                            id="polynomial-degree-input",
                            type="number",
                            min=1,
                            max=5,
                            value=2,
                            className="form-control"
                        )
                    ], id="prediction-options", style={'display': 'none'}),
                    
                    html.Hr(),
                    
                    html.Div([
                        html.H5("Compare with other stocks", className="card-title mb-3 mt-4"),
                        dcc.Dropdown(
                            id="comparison-dropdown",
                            options=[{'label': ticker, 'value': ticker} for ticker in available_tickers],
                            multi=True,
                            placeholder="Select stocks to compare",
                        ),
                    ]),
                    
                    html.Hr(),
                    
                    dbc.Button(
                        "Update", 
                        id="update-button", 
                        color="primary", 
                        className="w-100 mt-3"
                    ),
                    
                    dbc.Spinner(
                        dbc.Button(
                            "Refresh Data", 
                            id="refresh-button", 
                            color="secondary", 
                            className="w-100 mt-3"
                        )
                    ),
                ])
            ], className="mb-4")
        ], width=3),
        
        # Main content area with stock information and charts
        dbc.Col([
            # Stock Info Card
            dbc.Card([
                dbc.CardHeader(html.H4(id="stock-name-header", className="text-center")),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.P(["Current Price: ", html.Span(id="current-price")], className="mb-1 fw-bold"),
                            html.P(["Market Cap: ", html.Span(id="market-cap")], className="mb-1"),
                        ], width=4),
                        dbc.Col([
                            html.P(["Sector: ", html.Span(id="sector")], className="mb-1"),
                            html.P(["Industry: ", html.Span(id="industry")], className="mb-1"),
                        ], width=4),
                        dbc.Col([
                            html.P(["Target Price: ", html.Span(id="target-price")], className="mb-1"),
                            html.P(["Recommendation: ", html.Span(id="recommendation")], className="mb-1"),
                        ], width=4),
                    ])
                ])
            ], className="mb-4"),
            
            # Main Chart Card
            dbc.Card([
                dbc.CardHeader(html.H4(id="chart-title", className="text-center")),
                dbc.CardBody([
                    dcc.Loading(
                        dcc.Graph(id="main-chart", style={"height": "60vh"}),
                        type="circle"
                    )
                ])
            ], className="mb-4"),
            
            # Comparison Chart Card (conditionally displayed)
            html.Div([
                dbc.Card([
                    dbc.CardHeader(html.H4("Stock Comparison", className="text-center")),
                    dbc.CardBody([
                        dcc.Loading(
                            dcc.Graph(id="comparison-chart", style={"height": "40vh"}),
                            type="circle"
                        )
                    ])
                ])
            ], id="comparison-section", style={'display': 'none'}),
        ], width=9)
    ]),
    
    # Footer
    dbc.Row([
        dbc.Col([
            html.Hr(),
            html.P([
                "Data provided by Yahoo Finance API. Last updated: ",
                html.Span(id="last-update-time")
            ], className="text-center text-muted")
        ])
    ])
], fluid=True)


# Callback to show/hide additional options based on chart type
@app.callback(
    [Output("ma-options", "style"),
     Output("prediction-options", "style")],
    [Input("chart-type-dropdown", "value")]
)
def toggle_chart_options(chart_type):
    ma_style = {'display': 'block'} if chart_type in ['moving_averages', 'exponential_ma'] else {'display': 'none'}
    prediction_style = {'display': 'block'} if 'prediction' in chart_type else {'display': 'none'}
    return ma_style, prediction_style


# Callback to show/hide comparison section
@app.callback(
    Output("comparison-section", "style"),
    [Input("comparison-dropdown", "value")]
)
def toggle_comparison_section(comparison_tickers):
    if comparison_tickers and len(comparison_tickers) > 0:
        return {'display': 'block'}
    return {'display': 'none'}


# Callback to update stock info, charts, and last update time
@app.callback(
    [Output("stock-name-header", "children"),
     Output("current-price", "children"),
     Output("market-cap", "children"),
     Output("sector", "children"),
     Output("industry", "children"),
     Output("target-price", "children"),
     Output("recommendation", "children"),
     Output("main-chart", "figure"),
     Output("comparison-chart", "figure"),
     Output("chart-title", "children"),
     Output("last-update-time", "children")],
    [Input("update-button", "n_clicks"),
     Input("refresh-button", "n_clicks")],
    [State("ticker-dropdown", "value"),
     State("period-dropdown", "value"),
     State("interval-dropdown", "value"),
     State("chart-type-dropdown", "value"),
     State("ma-windows-input", "value"),
     State("prediction-days-input", "value"),
     State("polynomial-degree-input", "value"),
     State("comparison-dropdown", "value")],
    prevent_initial_call=False
)
def update_dashboard(n_clicks, refresh_clicks, ticker, period, interval, chart_type, 
                     ma_windows_str, prediction_days, polynomial_degree, comparison_tickers):
    # Get stock data
    data = data_fetcher.get_stock_data(ticker, period, interval)
    
    # Get stock info
    info = data_fetcher.get_stock_info(ticker)
    
    # Format market cap
    market_cap = "N/A"
    if info.get('market_cap') not in [None, 'N/A']:
        market_cap_num = info.get('market_cap')
        if market_cap_num >= 1e12:
            market_cap = f"${market_cap_num / 1e12:.2f}T"
        elif market_cap_num >= 1e9:
            market_cap = f"${market_cap_num / 1e9:.2f}B"
        elif market_cap_num >= 1e6:
            market_cap = f"${market_cap_num / 1e6:.2f}M"
    
    # Format current price
    current_price = "N/A"
    if info.get('current_price') not in [None, 'N/A']:
        current_price = f"${info.get('current_price'):.2f}"
    
    # Format target price
    target_price = "N/A"
    if info.get('target_price') not in [None, 'N/A']:
        target_price = f"${info.get('target_price'):.2f}"
    
    # Parse MA windows
    try:
        ma_windows = [int(w.strip()) for w in ma_windows_str.split(',')]
    except:
        ma_windows = [20, 50, 200]
    
    # Create chart based on selected type
    chart_title = f"{info.get('name', ticker)} - {dict(chart_type_options).get(chart_type, 'Chart')}"
    
    if chart_type == 'line':
        fig = create_line_chart(data, title=chart_title)
    elif chart_type == 'candlestick':
        fig = create_candlestick_chart(data, title=chart_title)
    elif chart_type == 'hollow_candlestick':
        fig = create_hollow_candlestick_chart(data, title=chart_title)
    elif chart_type == 'volume_bar':
        fig = create_volume_bar_chart(data, title=chart_title)
    elif chart_type == 'daily_returns_bar':
        fig = create_daily_returns_bar_chart(data, title=chart_title)
    elif chart_type == 'moving_averages':
        fig = create_moving_average_chart(data, windows=ma_windows, title=chart_title)
    elif chart_type == 'exponential_ma':
        fig = create_exponential_ma_chart(data, windows=ma_windows, title=chart_title)
    elif chart_type == 'linear_prediction':
        fig = create_linear_prediction_chart(data, days_to_predict=prediction_days, title=chart_title)
    elif chart_type == 'polynomial_prediction':
        fig = create_polynomial_prediction_chart(data, days_to_predict=prediction_days, 
                                               degree=polynomial_degree, title=chart_title)
    elif chart_type == 'prophet_prediction':
        fig = create_prophet_prediction_chart(data, days_to_predict=prediction_days, title=chart_title)
    else:
        fig = go.Figure()
    
    # Create comparison chart if comparison tickers are selected
    comparison_fig = go.Figure()
    if comparison_tickers and len(comparison_tickers) > 0:
        data_dict = {ticker: data}
        
        # Get data for comparison tickers
        for comp_ticker in comparison_tickers:
            comp_data = data_fetcher.get_stock_data(comp_ticker, period, interval)
            if not comp_data.empty:
                data_dict[comp_ticker] = comp_data
        
        comparison_fig = create_comparison_line_chart(data_dict, title=f"Performance Comparison (% Change)")
    
    # Get current timestamp
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    return (
        info.get('name', ticker),
        current_price,
        market_cap,
        info.get('sector', 'N/A'),
        info.get('industry', 'N/A'),
        target_price,
        info.get('recommendation', 'N/A').upper(),
        fig,
        comparison_fig,
        chart_title,
        current_time
    )


# Add some CSS to make it look nicer
app.index_string = """
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #f8f9fa;
            }
            .card {
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                border-radius: 8px;
                border: none;
            }
            .card-header {
                background-color: #f1f3f5;
                border-bottom: 1px solid #e9ecef;
            }
            .dash-graph {
                border-radius: 8px;
                overflow: hidden;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
"""


# Run the app
if __name__ == "__main__":
    app.run_server(debug=True)
