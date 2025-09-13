from flask import Flask, render_template, request
import mysql.connector
import re
import math

app = Flask(__name__)

# --- MySQL Connection ---
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Koti@2004",
    database="calculator_db"
)
cursor = db.cursor()

# --- Safe Expression Evaluation ---
def safe_eval(expr):
    expr = expr.replace('^','**')  # allow ^ for power
    try:
        result = eval(expr, {"__builtins__": None}, 
                      {"sin": math.sin, "cos": math.cos, "tan": math.tan, "sqrt": math.sqrt, "pi": math.pi, "e": math.e})
        return str(result)
    except:
        return "Error"

# --- Routes ---
@app.route('/', methods=['GET', 'POST'])
def index():
    page = int(request.args.get('page', 1))
    limit = 10
    offset = (page - 1) * limit
    result = None

    if request.method == 'POST':
        expression = request.form['expression']
        result = safe_eval(expression)
        
        # Store in DB
        cursor.execute(
            "INSERT INTO calculations (expression, result) VALUES (%s, %s)",
            (expression, result)
        )
        db.commit()

    # Fetch paginated history
    cursor.execute("SELECT expression, result, created_at FROM calculations ORDER BY id DESC LIMIT %s OFFSET %s",
                   (limit, offset))
    history = cursor.fetchall()

    return render_template('index.html', result=result, history=history, page=page, total_pages=1)

# --- Run Flask Server ---
if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
