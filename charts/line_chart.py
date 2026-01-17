import plotly.graph_objects as go
import pandas as pd


def create_line_chart(data, title="Stock Price Over Time"):
    """
    Create a line chart for stock price data.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data.
        title (str): Chart title.
        
    Returns:
        go.Figure: Plotly figure object.
    """
    if data.empty:
        return go.Figure()
    
    fig = go.Figure()
    
    # Add closing price line
    fig.add_trace(
        go.Scatter(
            x=data['Date'],
            y=data['Close'],
            mode='lines',
            name='Close Price',
            line=dict(color='blue', width=2)
        )
    )
    
    # Add volume as a separate axis if available
    if 'Volume' in data.columns:
        fig.add_trace(
            go.Scatter(
                x=data['Date'],
                y=data['Volume'],
                mode='lines',
                name='Volume',
                line=dict(color='gray', width=1),
                yaxis='y2'
            )
        )
        
        # Add a second y-axis for volume
        fig.update_layout(
            yaxis2=dict(
                title="Volume",
                titlefont=dict(color="gray"),
                tickfont=dict(color="gray"),
                anchor="x",
                overlaying="y",
                side="right"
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


def create_comparison_line_chart(data_dict, title="Stock Price Comparison"):
    """
    Create a line chart comparing multiple stocks.
    
    Args:
        data_dict (dict): Dictionary mapping ticker symbols to DataFrames.
        title (str): Chart title.
        
    Returns:
        go.Figure: Plotly figure object.
    """
    fig = go.Figure()
    
    # Add a line for each stock
    for ticker, data in data_dict.items():
        if not data.empty and 'Close' in data.columns and 'Date' in data.columns:
            # Normalize to percentage change from first day for better comparison
            first_price = data['Close'].iloc[0]
            normalized_prices = (data['Close'] / first_price - 1) * 100
            
            fig.add_trace(
                go.Scatter(
                    x=data['Date'],
                    y=normalized_prices,
                    mode='lines',
                    name=ticker
                )
            )
    
    # Update layout
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Percentage Change (%)",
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
