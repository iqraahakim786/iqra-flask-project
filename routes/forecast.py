from flask import Blueprint, render_template, request
from database.db_connection import get_connection
from models.demand_forecasting import predict_demand

forecast = Blueprint('forecast', __name__)

@forecast.route('/forecast', methods=['GET', 'POST'])
def demand_forecast():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT *, name AS product_name FROM products")
    products = cursor.fetchall()

    cursor.close()
    connection.close()

    result = None

    if request.method == 'POST':

        product_id = int(request.form['product_id'])

        result = predict_demand(product_id)

    return render_template(
        'forecast.html',
        products=products,
        result=result
    )
