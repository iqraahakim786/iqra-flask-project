import os
import pandas as pd
import matplotlib

matplotlib.use('Agg')

import matplotlib.pyplot as plt

from sklearn.linear_model import LinearRegression
from database.db_connection import get_connection


def predict_demand(product_id):

    connection = get_connection()

    query = """
        SELECT
            DATE(sale_date) AS sale_date,
            SUM(quantity_sold) AS total_quantity
        FROM sales
        WHERE product_id = %s
        GROUP BY DATE(sale_date)
        ORDER BY sale_date
    """

    data = pd.read_sql(
        query,
        connection,
        params=(product_id,)
    )

    connection.close()

    if len(data) < 2:
        return {
            "message": "Not enough sales data. Add sales on at least 2 different dates."
        }

    data['sale_date'] = pd.to_datetime(data['sale_date'])

    first_date = data['sale_date'].min()

    data['days'] = (
        data['sale_date'] - first_date
    ).dt.days

    X = data[['days']]
    y = data['total_quantity']

    model = LinearRegression()
    model.fit(X, y)

    last_day = data['days'].max()

    future_days = pd.DataFrame({
        'days': range(last_day + 1, last_day + 8)
    })

    predictions = model.predict(future_days)

    predictions = [
        max(0, round(float(value), 2))
        for value in predictions
    ]

    future_dates = [
        data['sale_date'].max() + pd.Timedelta(days=i)
        for i in range(1, 8)
    ]

    # Create graph
    project_folder = os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )

    chart_folder = os.path.join(
        project_folder, 'static', 'charts'
    )

    os.makedirs(chart_folder, exist_ok=True)

    chart_path = os.path.join(
        chart_folder, 'demand_forecast.png'
    )

    plt.figure(figsize=(9, 5))

    plt.plot(
        data['sale_date'],
        data['total_quantity'],
        marker='o',
        label='Past Sales'
    )

    plt.plot(
        future_dates,
        predictions,
        marker='o',
        linestyle='--',
        label='Predicted Demand'
    )

    plt.title('AI Demand Forecasting')
    plt.xlabel('Date')
    plt.ylabel('Quantity Sold')
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig(chart_path)
    plt.close()

    return {
        "message": "Prediction successful",
        "predictions": predictions,
        "chart": "charts/demand_forecast.png"
    }