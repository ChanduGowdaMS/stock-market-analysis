import plotly.graph_objects as go
import pandas as pd
import numpy as np


def calculate_moving_averages(data, windows=[20, 50, 200]):
    """
    Calculate various moving averages for the stock data.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data with Close column.
        windows (list): List of window sizes for moving averages.
        
    Returns:
        pd.DataFrame: DataFrame with added moving average columns.
    """
    if data.empty or 'Close' not in data.columns:
        return data
    
    # Create a copy to avoid modifying the original
    df = data.copy()
    
    # Calculate moving averages for each window size
    for window in windows:
        df[f'MA_{window}'] = df['Close'].rolling(window=window).mean()
    
    return df


def create_moving_average_chart(data, windows=[20, 50, 200], title="Moving Averages"):
    """
    Create a chart with price and moving averages.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data with Close column.
        windows (list): List of window sizes for moving averages.
        title (str): Chart title.
        
    Returns:
        go.Figure: Plotly figure object.
    """
    if data.empty or 'Close' not in data.columns:
        return go.Figure()
    
    # Calculate moving averages
    df = calculate_moving_averages(data, windows)
    
    # Create figure
    fig = go.Figure()
    
    # Add close price
    fig.add_trace(
        go.Scatter(
            x=df['Date'],
            y=df['Close'],
            mode='lines',
            name='Close Price',
            line=dict(color='black', width=2)
        )
    )
    
    # Add moving averages
    colors = ['blue', 'green', 'red', 'purple', 'orange']
    for i, window in enumerate(windows):
        if f'MA_{window}' in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df['Date'],
                    y=df[f'MA_{window}'],
                    mode='lines',
                    name=f'{window}-Day MA',
                    line=dict(color=colors[i % len(colors)], width=1.5)
                )
            )
    
    # Update layout
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Price",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        template="plotly_white",
        height=500,
    )
    
    # Add range slider
    fig.update_layout(
        xaxis=dict(
            rangeslider=dict(visible=True),
            rangeselector=dict(
                buttons=list([
                    dict(count=1, label="1m", step="month", stepmode="backward"),
                    dict(count=3, label="3m", step="month", stepmode="backward"),
                    dict(count=6, label="6m", step="month", stepmode="backward"),
                    dict(count=1, label="YTD", step="year", stepmode="todate"),
                    dict(count=1, label="1y", step="year", stepmode="backward"),
                    dict(step="all")
                ])
            )
        )
    )
    
    return fig


def create_exponential_ma_chart(data, windows=[12, 26], title="Exponential Moving Averages"):
    """
    Create a chart with price and exponential moving averages.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data with Close column.
        windows (list): List of window sizes for exponential moving averages.
        title (str): Chart title.
        
    Returns:
        go.Figure: Plotly figure object.
    """
    if data.empty or 'Close' not in data.columns:
        return go.Figure()
    
    # Create a copy to avoid modifying the original
    df = data.copy()
    
    # Calculate exponential moving averages
    for window in windows:
        df[f'EMA_{window}'] = df['Close'].ewm(span=window, adjust=False).mean()
    
    # Create MACD if 12 and 26 EMAs are calculated
    if 'EMA_12' in df.columns and 'EMA_26' in df.columns:
        df['MACD'] = df['EMA_12'] - df['EMA_26']
        df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
    
    # Create figure
    fig = go.Figure()
    
    # Add close price
    fig.add_trace(
        go.Scatter(
            x=df['Date'],
            y=df['Close'],
            mode='lines',
            name='Close Price',
            line=dict(color='black', width=2)
        )
    )
    
    # Add exponential moving averages
    colors = ['blue', 'red', 'green', 'purple', 'orange']
    for i, window in enumerate(windows):
        if f'EMA_{window}' in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df['Date'],
                    y=df[f'EMA_{window}'],
                    mode='lines',
                    name=f'{window}-Day EMA',
                    line=dict(color=colors[i % len(colors)], width=1.5)
                )
            )
    
    # Update layout
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Price",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        template="plotly_white",
        height=500,
    )
    
    # Add range slider
    fig.update_layout(
        xaxis=dict(
            rangeslider=dict(visible=True),
            rangeselector=dict(
                buttons=list([
                    dict(count=1, label="1m", step="month", stepmode="backward"),
                    dict(count=3, label="3m", step="month", stepmode="backward"),
                    dict(count=6, label="6m", step="month", stepmode="backward"),
                    dict(count=1, label="YTD", step="year", stepmode="todate"),
                    dict(count=1, label="1y", step="year", stepmode="backward"),
                    dict(step="all")
                ])
            )
        )
    )
    
    return fig
