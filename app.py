
import os
import tempfile

from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

from database import get_connection
from integrations.aws_s3 import upload_file_to_s3
from integrations.azure_blob import upload_file_to_azure
from integrations.salesforce import create_student_enquiry
from integrations.servicenow import create_support_ticket

app = Flask(__name__)


# HOME PAGE

@app.route("/")
def home():
    return render_template("index.html")


# INTEGRATIONS PAGE

@app.route("/integrations")
def integrations():
    return render_template("integrations.html")


# STUDENT MANAGEMENT

@app.route("/api/students", methods=["GET"])
def get_students():
    con = get_connection()
    cursor = con.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students ORDER BY id")
    students = cursor.fetchall()
    cursor.close()
    con.close()
    return jsonify(students)


@app.route("/api/students", methods=["POST"])
def add_student():
    data = request.get_json()

    con = get_connection()
    cursor = con.cursor()

    sql = """
        INSERT INTO students
        (name, department, year, attendance, marks)
        VALUES (%s, %s, %s, %s, %s)
    """

    values = (
        data["name"],
        data["department"],
        data["year"],
        data["attendance"],
        data["marks"]
    )

    cursor.execute(sql, values)
    con.commit()
    student_id = cursor.lastrowid

    cursor.close()
    con.close()

    return jsonify({
        "message": "Student added successfully",
        "id": student_id
    }), 201


@app.route("/api/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    data = request.get_json()

    con = get_connection()
    cursor = con.cursor()

    sql = """
        UPDATE students
        SET name = %s,
            department = %s,
            year = %s,
            attendance = %s,
            marks = %s
        WHERE id = %s
    """

    values = (
        data["name"],
        data["department"],
        data["year"],
        data["attendance"],
        data["marks"],
        student_id
    )

    cursor.execute(sql, values)
    con.commit()
    updated = cursor.rowcount

    cursor.close()
    con.close()

    if updated == 0:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({"message": "Student updated successfully"})


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    con = get_connection()
    cursor = con.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id = %s",
        (student_id,)
    )

    con.commit()
    deleted = cursor.rowcount

    cursor.close()
    con.close()

    if deleted == 0:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({"message": "Student deleted successfully"})


# DASHBOARD STATISTICS

@app.route("/api/dashboard")
def dashboard():
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            COUNT(*) AS total_students,
            COALESCE(ROUND(AVG(attendance), 2), 0)
                AS average_attendance,
            COALESCE(ROUND(AVG(marks), 2), 0)
                AS average_marks
        FROM students
    """)

    result = cursor.fetchone()

    cursor.close()
    con.close()

    return jsonify(result)


# PERFORMANCE PREDICTION

@app.route("/api/predict/<int:student_id>")
def predict(student_id):
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM students WHERE id = %s",
        (student_id,)
    )

    student = cursor.fetchone()

    cursor.close()
    con.close()

    if not student:
        return jsonify({"error": "Student not found"}), 404

    score = (
        float(student["attendance"]) * 0.4
        + float(student["marks"]) * 0.6
    )

    return jsonify({
        "student": student["name"],
        "performance_score": round(score, 2),
        "prediction": "Good" if score >= 75 else "Needs Improvement"
    })


# AWS S3 INTEGRATION

@app.route("/api/integrations/aws/upload", methods=["POST"])
def aws_upload():
    uploaded_file = request.files.get("file")
    bucket = os.getenv("AWS_S3_BUCKET")

    if not uploaded_file or not uploaded_file.filename:
        return jsonify({
            "success": False,
            "message": "Select a file"
        }), 400

    if not bucket:
        return jsonify({
            "success": False,
            "message": "AWS S3 bucket is not configured"
        }), 400

    filename = secure_filename(uploaded_file.filename)
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False) as temp:
            temp_path = temp.name

        uploaded_file.save(temp_path)

        result = upload_file_to_s3(temp_path, bucket, filename)

        return jsonify(result), 200 if result["success"] else 502

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


# AZURE BLOB INTEGRATION

@app.route("/api/integrations/azure/upload", methods=["POST"])
def azure_upload():
    uploaded_file = request.files.get("file")
    container = os.getenv("AZURE_STORAGE_CONTAINER")

    if not uploaded_file or not uploaded_file.filename:
        return jsonify({
            "success": False,
            "message": "Select a file"
        }), 400

    if not container:
        return jsonify({
            "success": False,
            "message": "Azure container is not configured"
        }), 400

    filename = secure_filename(uploaded_file.filename)
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False) as temp:
            temp_path = temp.name

        uploaded_file.save(temp_path)

        result = upload_file_to_azure(
            temp_path, container, filename
        )

        return jsonify(result), 200 if result["success"] else 502

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


# SALESFORCE CRM INTEGRATION

@app.route("/api/integrations/salesforce/enquiry", methods=["POST"])
def salesforce_enquiry():
    data = request.get_json(silent=True) or {}

    required = ["student_name", "email", "enquiry"]

    if not all(data.get(field) for field in required):
        return jsonify({
            "success": False,
            "message": "Enter student name, email and enquiry"
        }), 400

    result = create_student_enquiry(
        data["student_name"],
        data["email"],
        data["enquiry"]
    )

    return jsonify(result), 200 if result["success"] else 502


# SERVICENOW SUPPORT INTEGRATION

@app.route("/api/integrations/servicenow/ticket", methods=["POST"])
def servicenow_ticket():
    data = request.get_json(silent=True) or {}

    required = [
        "student_name",
        "short_description",
        "description"
    ]

    if not all(data.get(field) for field in required):
        return jsonify({
            "success": False,
            "message": "Enter student name and ticket details"
        }), 400

    result = create_support_ticket(
        data["student_name"],
        data["short_description"],
        data["description"]
    )

    return jsonify(result), 200 if result["success"] else 502


if __name__ == "__main__":
    app.run(debug=True)
