from flask import Flask, request, jsonify

app = Flask(__name__)

# ------------------ DATA ------------------
records = []

users = [
    {"id": 1, "name": "Sai", "role": "admin", "active": True},
    {"id": 2, "name": "User1", "role": "viewer", "active": True}
]

# ------------------ ROLE DECORATOR ------------------
def require_role(roles):
    def decorator(f):
        def wrapper(*args, **kwargs):
            role = request.headers.get("role")
            if role not in roles:
                return jsonify({"error": "Access denied"}), 403
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

# ------------------ HOME ------------------
@app.route('/')
def home():
    return {"message": "Finance Backend Running"}

# ------------------ USERS ------------------
@app.route('/users', methods=['GET'])
@require_role(["admin"])
def get_users():
    return jsonify(users)

@app.route('/users', methods=['POST'])
@require_role(["admin"])
def create_user():
    data = request.json

    if not data.get("name"):
        return {"error": "Name required"}, 400

    user = {
        "id": len(users) + 1,
        "name": data["name"],
        "role": data.get("role", "viewer"),
        "active": True
    }

    users.append(user)
    return user

# ------------------ RECORDS ------------------
@app.route('/records', methods=['POST'])
@require_role(["admin"])
def create_record():
    data = request.json

    if not data.get("amount") or not data.get("type"):
        return {"error": "Invalid input"}, 400

    record = {
        "id": len(records) + 1,
        "amount": data["amount"],
        "type": data["type"],
        "category": data.get("category", "general")
    }

    records.append(record)
    return record

@app.route('/records', methods=['GET'])
@require_role(["admin", "analyst", "viewer"])
def get_records():
    type_filter = request.args.get("type")
    category_filter = request.args.get("category")

    filtered = records

    if type_filter:
        filtered = [r for r in filtered if r["type"] == type_filter]

    if category_filter:
        filtered = [r for r in filtered if r["category"] == category_filter]

    return jsonify(filtered)

@app.route('/records/<int:id>', methods=['PUT'])
@require_role(["admin"])
def update_record(id):
    data = request.json

    for r in records:
        if r["id"] == id:
            r.update(data)
            return r

    return {"error": "Record not found"}, 404

@app.route('/records/<int:id>', methods=['DELETE'])
@require_role(["admin"])
def delete_record(id):
    global records
    records = [r for r in records if r["id"] != id]
    return {"message": "Deleted"}

# ------------------ DASHBOARD ------------------
@app.route('/dashboard')
@require_role(["admin", "analyst"])
def dashboard():
    income = sum(r["amount"] for r in records if r["type"] == "income")
    expense = sum(r["amount"] for r in records if r["type"] == "expense")

    category_totals = {}
    for r in records:
        category_totals[r["category"]] = category_totals.get(r["category"], 0) + r["amount"]

    return {
        "total_income": income,
        "total_expense": expense,
        "net_balance": income - expense,
        "category_totals": category_totals
    }

# ------------------ RUN ------------------
if __name__ == '__main__':
    app.run(debug=True)
