from flask import Flask, render_template, session, redirect, url_for
import os

from config import SECRET_KEY
from database.db_connection import get_connection

from routes.auth import auth
from routes.products import products
from routes.sales import sales
from routes.purchases import purchases
from routes.forecast import forecast
from routes.reports import reports

app = Flask(__name__)
app.secret_key = SECRET_KEY

app.register_blueprint(auth)
app.register_blueprint(products)
app.register_blueprint(sales)
app.register_blueprint(purchases)
app.register_blueprint(forecast)
app.register_blueprint(reports)

# Dashboard
@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    # Agar DB connect na ho, to 0 dikhao, crash mat karo
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) AS total FROM products")
        total_products = cursor.fetchone()['total']

        cursor.execute("SELECT SUM(quantity) AS total FROM products")
        available_stock = cursor.fetchone()['total'] or 0

        cursor.execute("SELECT SUM(total_amount) AS total FROM sales")
        total_sales = cursor.fetchone()['total'] or 0

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM products
            WHERE quantity <= reorder_level
        """)
        low_stock_products = cursor.fetchone()['total']

        cursor.close()
        connection.close()

    except Exception as e:
        print("DB Error:", e)
        total_products = 0
        available_stock = 0
        total_sales = 0
        low_stock_products = 0

    return render_template(
        'dashboard.html',
        total_products=total_products,
        available_stock=available_stock,
        total_sales=total_sales,
        low_stock_products=low_stock_products
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
