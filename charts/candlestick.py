import plotly.graph_objects as go
import pandas as pd


def create_candlestick_chart(data, title="Candlestick Chart"):
    """
    Create a candlestick chart for stock price data.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data with OHLC columns.
        title (str): Chart title.
        
    Returns:
        go.Figure: Plotly figure object.
    """
    if data.empty or not all(col in data.columns for col in ['Open', 'High', 'Low', 'Close']):
        return go.Figure()
    
    # Create figure
    fig = go.Figure()
    
    # Add candlestick trace
    fig.add_trace(
        go.Candlestick(
            x=data['Date'],
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name="OHLC",
            increasing_line_color='green',
            decreasing_line_color='red'
        )
    )
    
    # Add volume as bar chart on secondary y-axis if available
    if 'Volume' in data.columns:
        fig.add_trace(
            go.Bar(
                x=data['Date'],
                y=data['Volume'],
                name="Volume",
                marker_color='rgba(100, 100, 100, 0.3)',
                yaxis="y2"
            )
        )
        
        # Add second y-axis for volume
        fig.update_layout(
            yaxis2=dict(
                title="Volume",
                overlaying="y",
                side="right",
                showgrid=False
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
        height=600,
    )
    
    # Add range slider and selector
    fig.update_layout(
        xaxis=dict(
            rangeslider=dict(visible=True),
            rangeselector=dict(
                buttons=list([
                    dict(count=7, label="1w", step="day", stepmode="backward"),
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


def create_hollow_candlestick_chart(data, title="Hollow Candlestick Chart"):
    """
    Create a hollow candlestick chart which emphasizes trend reversals.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data with OHLC columns.
        title (str): Chart title.
        
    Returns:
        go.Figure: Plotly figure object.
    """
    if data.empty or not all(col in data.columns for col in ['Open', 'High', 'Low', 'Close']):
        return go.Figure()
    
    # Create DataFrame for hollow candlesticks
    df = data.copy()
    
    # Create up and down DataFrames
    up_idx = df['Close'] > df['Open']
    down_idx = df['Open'] >= df['Close']
    
    # Create figure
    fig = go.Figure()
    
    # Add hollow candlesticks for uptrend (white/hollow candlesticks)
    fig.add_trace(
        go.Candlestick(
            x=df.loc[up_idx, 'Date'],
            open=df.loc[up_idx, 'Open'],
            high=df.loc[up_idx, 'High'],
            low=df.loc[up_idx, 'Low'],
            close=df.loc[up_idx, 'Close'],
            name="Up",
            increasing_line_color='green',
            increasing_fillcolor='rgba(0,255,0,0.1)',
            decreasing_line_color='green',
            decreasing_fillcolor='rgba(0,255,0,0.1)',
            line=dict(width=1),
        )
    )
    
    # Add filled candlesticks for downtrend (filled red candlesticks)
    fig.add_trace(
        go.Candlestick(
            x=df.loc[down_idx, 'Date'],
            open=df.loc[down_idx, 'Open'],
            high=df.loc[down_idx, 'High'],
            low=df.loc[down_idx, 'Low'],
            close=df.loc[down_idx, 'Close'],
            name="Down",
            increasing_line_color='red',
            increasing_fillcolor='red',
            decreasing_line_color='red',
            decreasing_fillcolor='red',
            line=dict(width=1),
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
        height=600,
    )
    
    # Add range slider
    fig.update_layout(
        xaxis=dict(
            rangeslider=dict(visible=True),
            rangeselector=dict(
                buttons=list([
                    dict(count=7, label="1w", step="day", stepmode="backward"),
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
