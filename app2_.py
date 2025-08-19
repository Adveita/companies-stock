import dash
from dash import dcc, html, Input, Output
import yfinance as yf
import plotly.graph_objs as go
import pandas as pd
import datetime

# Initialize Dash app
app = dash.Dash(__name__)
server = app.server  # for deployment (e.g., Render/Heroku)

# Companies list
COMPANIES = {
    "Apple": "AAPL",
    "Google": "GOOGL",
    "Microsoft": "MSFT",
    "Amazon": "AMZN"
}

# Layout
app.layout = html.Div([
    html.H1("📊 Stock Dashboard", style={"textAlign": "center"}),  # Only Stock Dashboard in heading

    html.Label("Select Company:"),
    dcc.Dropdown(
        id="stock-dropdown",
        options=[{"label": name, "value": ticker} for name, ticker in COMPANIES.items()],
        value="AAPL",
        clearable=False
    ),

    dcc.DatePickerRange(
        id="date-range",
        start_date="2023-01-01",
        end_date=datetime.date.today().strftime("%Y-%m-%d"),
    ),

    dcc.Graph(id="stock-graph")
])

# Callback
@app.callback(
    Output("stock-graph", "figure"),
    [Input("stock-dropdown", "value"),
     Input("date-range", "start_date"),
     Input("date-range", "end_date")]
)
def update_graph(ticker, start_date, end_date):
    if not ticker:
        return go.Figure()

    # Fetch stock data
    df = yf.download(ticker, start=start_date, end=end_date)

    if df.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="⚠️ No data available",
            xref="paper", yref="paper",
            showarrow=False,
            font=dict(size=20)
        )
        return fig

    # Moving averages
    df["MA20"] = df["Close"].rolling(20).mean()
    df["MA50"] = df["Close"].rolling(50).mean()

    # Candlestick chart
    fig = go.Figure(data=[
        go.Candlestick(
            x=df.index,
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name="Candlestick"
        ),
        go.Scatter(
            x=df.index,
            y=df["MA20"],
            mode="lines",
            name="MA20 (20-day)",
            line=dict(color="blue")
        ),
        go.Scatter(
            x=df.index,
            y=df["MA50"],
            mode="lines",
            name="MA50 (50-day)",
            line=dict(color="orange")
        )
    ])

    fig.update_layout(
        title=f"{ticker} Stock Price",  # Title above chart
        xaxis_title="Date",
        yaxis_title="Price (USD)",
        xaxis_rangeslider_visible=False,
        template="plotly_dark"
    )
    return fig


if __name__ == "__main__":
    app.run(debug=True)







