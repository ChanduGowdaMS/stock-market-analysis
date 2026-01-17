import plotly.graph_objects as go
import pandas as pd


def create_volume_bar_chart(data, title="Trading Volume"):
    """
    Create a bar chart showing trading volume.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data.
        title (str): Chart title.
        
    Returns:
        go.Figure: Plotly figure object.
    """
    if data.empty or 'Volume' not in data.columns:
        return go.Figure()
    
    # Create figure
    fig = go.Figure()
    
    # Add volume bars
    fig.add_trace(
        go.Bar(
            x=data['Date'],
            y=data['Volume'],
            name='Volume',
            marker_color='rgba(58, 71, 80, 0.6)'
        )
    )
    
    # Update layout
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Volume",
        hovermode="x unified",
        template="plotly_white",
        height=400,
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


def create_daily_returns_bar_chart(data, title="Daily Returns"):
    """
    Create a bar chart showing daily returns.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data.
        title (str): Chart title.
        
    Returns:
        go.Figure: Plotly figure object.
    """
    if data.empty or 'Close' not in data.columns:
        return go.Figure()
    
    # Calculate daily returns
    data = data.copy()
    data['Daily_Return'] = data['Close'].pct_change() * 100
    data = data.dropna()
    
    # Create positive and negative return masks
    pos_returns = data['Daily_Return'] >= 0
    neg_returns = data['Daily_Return'] < 0
    
    # Create figure
    fig = go.Figure()
    
    # Add positive returns
    fig.add_trace(
        go.Bar(
            x=data.loc[pos_returns, 'Date'],
            y=data.loc[pos_returns, 'Daily_Return'],
            name='Positive Returns',
            marker_color='rgba(0, 153, 51, 0.7)'
        )
    )
    
    # Add negative returns
    fig.add_trace(
        go.Bar(
            x=data.loc[neg_returns, 'Date'],
            y=data.loc[neg_returns, 'Daily_Return'],
            name='Negative Returns',
            marker_color='rgba(255, 0, 0, 0.7)'
        )
    )
    
    # Update layout
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Daily Return (%)",
        hovermode="x unified",
        barmode='relative',
        template="plotly_white",
        height=400,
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
                    dict(step="all")
                ])
            )
        )
    )
    
    return fig
