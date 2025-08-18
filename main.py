from flask import Flask, render_template, request, jsonify, session
from query import QueryExecutor
from datetime import datetime
import threading
import pyautogui
import webview
import sys
import os


app = Flask(__name__)
app.secret_key = os.urandom(24)
scwidth, scheight = pyautogui.size()


def get_resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


def get_exe_directory():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))
database_path = os.path.join(get_exe_directory(), 'database.db')
db_executor = QueryExecutor(database_path)


def setup_database():
    try:
        db_executor.execute_sql_file()
    except Exception as e:
        print(f"An error occurred during database setup: {e}")


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    employee = data.get('employee')
    password = data.get('password')
    if not employee or not password:
        return jsonify({'success': False, 'message': 'Employee and password are required.'}), 400
    query = "SELECT * FROM users WHERE Employee = ? AND Password = ?"
    user = db_executor.execute_custom_query(query, (employee, password))
    if user:
        session['user_id'] = user[0]['id']
        session['employee'] = user[0]['Employee']
        session['initials'] = user[0]['Initials']
        return jsonify({'success': True, 'employee': user[0]['Employee']})
    else:
        return jsonify({'success': False, 'message': 'Invalid credentials.'}), 401


@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    employee = data.get('employee')
    password = data.get('password')
    initials = data.get('initials')
    if not all([employee, password, initials]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    try:
        existing_user = db_executor.execute_custom_query(
            "SELECT * FROM users WHERE Employee = ?",
            (employee,)
        )
        if existing_user:
            return jsonify({'success': False, 'message': 'Employee already exists'}), 400
        query = "INSERT INTO users (Employee, Password, Initials) VALUES (?, ?, ?)"
        db_executor.execute_custom_query(query, (employee, password, initials))
        return jsonify({'success': True, 'message': 'User created successfully'})
    except Exception as e:
        print(f"Error creating user: {e}")
        return jsonify({'success': False, 'message': 'Database error'}), 500


@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True})


@app.route('/api/logs', methods=['GET'])
def get_logs():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    query = """SELECT l.id, l.employee_id, l.timestamp, l.message, u.Initials
            FROM logs l JOIN users u ON l.employee_id = u.id
            ORDER BY l.id DESC"""
    logs = db_executor.execute_custom_query(query)
    for log in logs:
        dt_object = datetime.fromisoformat(log['timestamp'])
        log['timestamp_formatted'] = dt_object.strftime('%I:%M %p').lower()
    return jsonify({'success': True, 'logs': logs, 'current_user_id': session.get('user_id')})


@app.route('/api/logs', methods=['POST'])
def add_log():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    data = request.get_json()
    message = data.get('message')
    if not message:
        return jsonify({'success': False, 'message': 'Log message cannot be empty.'}), 400
    timestamp = datetime.now().isoformat()
    employee_id = session['user_id']
    query = "INSERT INTO logs (employee_id, timestamp, message) VALUES (?, ?, ?)"
    db_executor.execute_custom_query(query, (employee_id, timestamp, message))
    return jsonify({'success': True, 'message': 'Log added successfully.'})


@app.route('/api/logs/<int:log_id>', methods=['PUT'])
def update_log(log_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    data = request.get_json()
    new_message = data.get('message')
    current_user_id = session['user_id']
    log_query = "SELECT employee_id FROM logs WHERE id = ?"
    log = db_executor.execute_custom_query(log_query, (log_id,))
    if not log or log[0]['employee_id'] != current_user_id:
        return jsonify({'success': False, 'message': 'Permission denied.'}), 403
    update_query = "UPDATE logs SET message = ? WHERE id = ?"
    db_executor.execute_custom_query(update_query, (new_message, log_id))
    return jsonify({'success': True, 'message': 'Log updated.'})


@app.route('/api/logs/<int:log_id>', methods=['DELETE'])
def delete_log(log_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    current_user_id = session['user_id']
    log_query = "SELECT employee_id FROM logs WHERE id = ?"
    log = db_executor.execute_custom_query(log_query, (log_id,))
    if not log or log[0]['employee_id'] != current_user_id:
        return jsonify({'success': False, 'message': 'Permission denied.'}), 403
    delete_query = "DELETE FROM logs WHERE id = ?"
    db_executor.execute_custom_query(delete_query, (log_id,))
    return jsonify({'success': True, 'message': 'Log deleted.'})


def run_flask():
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)


if __name__ == '__main__':
    setup_database()
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    webview.create_window(
        'Employee Logger',
        'http://127.0.0.1:5000',
        width=int(scwidth/2.07),
        height=int(scheight*0.91),
        x=int(scwidth/1.96),
        y=44,
        resizable=True
    )
    webview.start()