import plotly.graph_objects as go
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from prophet import Prophet


def create_linear_prediction_chart(data, days_to_predict=30, title="Linear Prediction"):
    """
    Create a chart with linear regression prediction.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data with Close column.
        days_to_predict (int): Number of days to predict into the future.
        title (str): Chart title.
        
    Returns:
        go.Figure: Plotly figure object.
    """
    if data.empty or 'Close' not in data.columns or len(data) < 10:
        return go.Figure()
    
    # Create a copy to avoid modifying the original
    df = data.copy()
    
    # Create sequence for days
    df['Day'] = np.arange(len(df))
    
    # Prepare data for linear regression
    X = df['Day'].values.reshape(-1, 1)
    y = df['Close'].values
    
    # Create and fit the linear regression model
    model = LinearRegression()
    model.fit(X, y)
    
    # Generate future dates for prediction
    last_date = df['Date'].iloc[-1]
    future_days = pd.date_range(start=last_date, periods=days_to_predict + 1)[1:]
    
    # Predict future prices
    future_x = np.arange(len(df), len(df) + days_to_predict).reshape(-1, 1)
    future_y = model.predict(future_x)
    
    # Create prediction DataFrame
    prediction_df = pd.DataFrame({
        'Date': future_days,
        'Predicted_Close': future_y
    })
    
    # Create figure
    fig = go.Figure()
    
    # Add historical close price
    fig.add_trace(
        go.Scatter(
            x=df['Date'],
            y=df['Close'],
            mode='lines',
            name='Historical Close',
            line=dict(color='blue', width=2)
        )
    )
    
    # Add linear regression prediction
    fig.add_trace(
        go.Scatter(
            x=prediction_df['Date'],
            y=prediction_df['Predicted_Close'],
            mode='lines',
            name='Linear Prediction',
            line=dict(color='red', width=2, dash='dash')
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
    
    return fig


def create_polynomial_prediction_chart(data, days_to_predict=30, degree=2, title="Polynomial Prediction"):
    """
    Create a chart with polynomial regression prediction.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data with Close column.
        days_to_predict (int): Number of days to predict into the future.
        degree (int): Degree of the polynomial.
        title (str): Chart title.
        
    Returns:
        go.Figure: Plotly figure object.
    """
    if data.empty or 'Close' not in data.columns or len(data) < 10:
        return go.Figure()
    
    # Create a copy to avoid modifying the original
    df = data.copy()
    
    # Create sequence for days
    df['Day'] = np.arange(len(df))
    
    # Prepare data for polynomial regression
    X = df['Day'].values.reshape(-1, 1)
    y = df['Close'].values
    
    # Transform features to polynomial features
    poly = PolynomialFeatures(degree=degree)
    X_poly = poly.fit_transform(X)
    
    # Create and fit the polynomial regression model
    model = LinearRegression()
    model.fit(X_poly, y)
    
    # Generate future dates for prediction
    last_date = df['Date'].iloc[-1]
    future_days = pd.date_range(start=last_date, periods=days_to_predict + 1)[1:]
    
    # Predict future prices
    future_x = np.arange(len(df), len(df) + days_to_predict).reshape(-1, 1)
    future_x_poly = poly.transform(future_x)
    future_y = model.predict(future_x_poly)
    
    # Create prediction DataFrame
    prediction_df = pd.DataFrame({
        'Date': future_days,
        'Predicted_Close': future_y
    })
    
    # Create figure
    fig = go.Figure()
    
    # Add historical close price
    fig.add_trace(
        go.Scatter(
            x=df['Date'],
            y=df['Close'],
            mode='lines',
            name='Historical Close',
            line=dict(color='blue', width=2)
        )
    )
    
    # Add polynomial regression prediction
    fig.add_trace(
        go.Scatter(
            x=prediction_df['Date'],
            y=prediction_df['Predicted_Close'],
            mode='lines',
            name=f'Polynomial (degree={degree}) Prediction',
            line=dict(color='green', width=2, dash='dash')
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
    
    return fig


def create_prophet_prediction_chart(data, days_to_predict=30, title="Prophet Prediction"):
    """
    Create a chart with Facebook Prophet prediction.
    
    Args:
        data (pd.DataFrame): DataFrame containing stock data with Close column.
        days_to_predict (int): Number of days to predict into the future.
        title (str): Chart title.
        
    Returns:
        go.Figure: Plotly figure object.
    """
    if data.empty or 'Close' not in data.columns or len(data) < 10:
        return go.Figure()
    
    # Create a copy to avoid modifying the original
    df = data.copy()
    
    # Prepare data for Prophet
    prophet_data = df[['Date', 'Close']].rename(columns={'Date': 'ds', 'Close': 'y'})
    
    # Create and fit the Prophet model
    model = Prophet(daily_seasonality=True, yearly_seasonality=True, weekly_seasonality=True)
    model.fit(prophet_data)
    
    # Create future dataframe for prediction
    future = model.make_future_dataframe(periods=days_to_predict)
    forecast = model.predict(future)
    
    # Create figure
    fig = go.Figure()
    
    # Add historical close price
    fig.add_trace(
        go.Scatter(
            x=df['Date'],
            y=df['Close'],
            mode='lines',
            name='Historical Close',
            line=dict(color='blue', width=2)
        )
    )
    
    # Add Prophet prediction
    fig.add_trace(
        go.Scatter(
            x=forecast['ds'][len(df):],
            y=forecast['yhat'][len(df):],
            mode='lines',
            name='Prophet Prediction',
            line=dict(color='purple', width=2, dash='dash')
        )
    )
    
    # Add prediction intervals
    fig.add_trace(
        go.Scatter(
            x=forecast['ds'][len(df):],
            y=forecast['yhat_upper'][len(df):],
            mode='lines',
            name='Upper Bound',
            line=dict(color='rgba(200, 0, 200, 0.2)', width=0),
            showlegend=False
        )
    )
    
    fig.add_trace(
        go.Scatter(
            x=forecast['ds'][len(df):],
            y=forecast['yhat_lower'][len(df):],
            mode='lines',
            name='Lower Bound',
            line=dict(color='rgba(200, 0, 200, 0.2)', width=0),
            fill='tonexty',
            fillcolor='rgba(200, 0, 200, 0.2)',
            showlegend=False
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
    
    return fig
