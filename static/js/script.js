
let allStudents = [];

async function loadDashboard() {
    const response = await fetch("/api/dashboard");
    const data = await response.json();

    document.getElementById("totalStudents").textContent = data.total_students;
    document.getElementById("averageAttendance").textContent = data.average_attendance + "%";
    document.getElementById("averageMarks").textContent = data.average_marks;
}

async function loadStudents() {
    const response = await fetch("/api/students");
    allStudents = await response.json();
    displayStudents(allStudents);
}

function displayStudents(students) {
    const table = document.getElementById("studentTable");
    table.innerHTML = "";

    students.forEach(student => {
        const row = document.createElement("tr");

        [
            student.id,
            student.name,
            student.department,
            student.year,
            student.attendance + "%",
            student.marks
        ].forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        const predictionCell = document.createElement("td");
        const score = Number(student.attendance) * 0.4 +
                      Number(student.marks) * 0.6;

        predictionCell.textContent =
            score >= 75 ? "Good" : "Needs Improvement";

        row.appendChild(predictionCell);

        const actionCell = document.createElement("td");

        const editButton = document.createElement("button");
        editButton.textContent = "Edit";
        editButton.onclick = () => editStudent(student);

        const deleteButton = document.createElement("button");
        deleteButton.textContent = "Delete";
        deleteButton.onclick = () => deleteStudent(student.id);

        actionCell.appendChild(editButton);
        actionCell.appendChild(deleteButton);
        row.appendChild(actionCell);

        table.appendChild(row);
    });
}

document.getElementById("searchInput").addEventListener("input", function() {
    const searchText = this.value.trim().toLowerCase();

    const filteredStudents = allStudents.filter(student =>
        student.name.toLowerCase().includes(searchText)
    );

    displayStudents(filteredStudents);
});

async function editStudent(student) {
    const name = prompt("Enter student name:", student.name);
    if (name === null || !name.trim()) return;

    const department = prompt("Enter department:", student.department);
    if (department === null || !department.trim()) return;

    const year = prompt("Enter year:", student.year);
    if (year === null) return;

    const attendance = prompt("Enter attendance:", student.attendance);
    if (attendance === null) return;

    const marks = prompt("Enter marks:", student.marks);
    if (marks === null) return;

    const updatedStudent = {
        name: name.trim(),
        department: department.trim(),
        year: Number(year),
        attendance: Number(attendance),
        marks: Number(marks)
    };

    if (
        !Number.isInteger(updatedStudent.year) ||
        updatedStudent.year < 1 ||
        updatedStudent.year > 4 ||
        !Number.isFinite(updatedStudent.attendance) ||
        updatedStudent.attendance < 0 ||
        updatedStudent.attendance > 100 ||
        !Number.isFinite(updatedStudent.marks) ||
        updatedStudent.marks < 0 ||
        updatedStudent.marks > 100
    ) {
        alert("Please enter valid year, attendance and marks.");
        return;
    }

    const response = await fetch("/api/students/" + student.id, {
        method: "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(updatedStudent)
    });

    if (response.ok) {
        alert("Student updated successfully!");
        await refreshData();
    } else {
        alert("Unable to update student.");
    }
}

async function deleteStudent(id) {
    if (!confirm("Are you sure you want to delete this student?")) {
        return;
    }

    const response = await fetch("/api/students/" + id, {
        method: "DELETE"
    });

    if (response.ok) {
        alert("Student deleted successfully!");
        await refreshData();
    } else {
        alert("Unable to delete student.");
    }
}

async function refreshData() {
    await loadDashboard();
    await loadStudents();
}

document.getElementById("studentForm").addEventListener("submit", async function(event) {
    event.preventDefault();

    const student = {
        name: document.getElementById("name").value,
        department: document.getElementById("department").value,
        year: document.getElementById("year").value,
        attendance: document.getElementById("attendance").value,
        marks: document.getElementById("marks").value
    };

    const response = await fetch("/api/students", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(student)
    });

    if (response.ok) {
        document.getElementById("message").textContent =
            "Student added successfully!";

        this.reset();
        document.getElementById("searchInput").value = "";
        await refreshData();
    } else {
        document.getElementById("message").textContent =
            "Unable to add student.";
    }
});

refreshData();
