
from flask import Flask, render_template, request, jsonify
from hierarchy import EmployeeHierarchy

app = Flask(__name__)

company = EmployeeHierarchy()


@app.route("/")
def home():
    return render_template("index.html")


# GET ACTIVE EMPLOYEES
@app.route("/api/employees", methods=["GET"])
def employees():
    return jsonify(company.get_employees())


# GET ALL EMPLOYEES INCLUDING RESIGNED
@app.route("/api/employees/all", methods=["GET"])
def all_employees():
    return jsonify(company.get_all_employees())


# ADD NEW EMPLOYEE
@app.route("/api/employees", methods=["POST"])
def add_employee():

    data = request.get_json(silent=True) or {}

    emp_id = str(data.get("emp_id", "")).strip().upper()
    name = str(data.get("name", "")).strip()
    manager_id = str(data.get("manager_id", "")).strip().upper()

    if not emp_id or not name:
        return jsonify({
            "success": False,
            "message": "Employee ID and name are required."
        }), 400

    if not manager_id:
        manager_id = None

    success, message = company.add_employee(
        emp_id, name, manager_id
    )

    if not success:
        return jsonify({
            "success": False,
            "message": message
        }), 400

    return jsonify({
        "success": True,
        "message": message
    }), 201


# FIND REPORTING PATH
@app.route("/api/reporting-path/<emp_id>")
def reporting_path(emp_id):

    path = company.get_reporting_path(emp_id)

    if path is None:
        return jsonify({
            "error": "Employee not found or invalid path"
        }), 404

    return jsonify({"path": path})


# MATHEMATICAL ANALYSIS
@app.route("/api/analysis")
def analysis():

    return jsonify({
        "has_cycle": company.has_cycle(),
        "partial_order": company.verify_partial_order()
    })


# RESIGN EMPLOYEE
@app.route("/api/employees/<emp_id>/resign", methods=["POST"])
def resign_employee(emp_id):

    data = request.get_json(silent=True) or {}

    replacement_manager_id = str(
        data.get("replacement_manager_id", "")
    ).strip().upper()

    if not replacement_manager_id:
        replacement_manager_id = None

    success, message = company.resign_employee(
        emp_id,
        replacement_manager_id
    )

    if not success:
        return jsonify({
            "success": False,
            "message": message
        }), 400

    return jsonify({
        "success": True,
        "message": message
    })


# RUN SERVER FOR OTHER DEVICES ON THE SAME NETWORK
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
