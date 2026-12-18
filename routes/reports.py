from flask import Blueprint, render_template
from database.db_connection import get_connection

reports = Blueprint('reports', __name__)


@reports.route('/reports')
def sales_reports():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT COALESCE(SUM(total_amount), 0) AS total_sales
        FROM sales
    """)

    total_sales = cursor.fetchone()['total_sales']

    cursor.execute("""
        SELECT COALESCE(SUM(quantity_sold), 0) AS total_quantity
        FROM sales
    """)

    total_quantity = cursor.fetchone()['total_quantity']

    cursor.execute("""
        SELECT
            products.product_name,
            SUM(sales.quantity_sold) AS quantity_sold,
            SUM(sales.total_amount) AS total_amount
        FROM sales
        JOIN products
        ON sales.product_id = products.product_id
        GROUP BY products.product_id, products.product_name
        ORDER BY total_amount DESC
    """)

    product_sales = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'reports.html',
        total_sales=total_sales,
        total_quantity=total_quantity,
        product_sales=product_sales
    )