
import sqlite3
from pathlib import Path


class EmployeeHierarchy:

    def __init__(self):
        self.db_path = Path(__file__).with_name("employees.db")
        self.initialize_database()

    # DATABASE CONNECTION

    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    # INITIALIZE DATABASE

    def initialize_database(self):
        with self.connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    emp_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    manager_id TEXT,
                    status TEXT NOT NULL DEFAULT 'Active',
                    FOREIGN KEY (manager_id)
                    REFERENCES employees(emp_id)
                )
            """)

            initial_employees = [
                ("E001", "Aarav Sharma", None),
                ("E002", "Meera Reddy", "E001"),
                ("E003", "Rohan Kumar", "E001"),
                ("E004", "Ananya Rao", "E002"),
                ("E005", "Ishaan Verma", "E002"),
                ("E006", "Diya Nair", "E003"),
                ("E007", "Kabir Das", "E003"),
                ("E008", "Sana Iyer", "E002")
            ]

            connection.executemany("""
                INSERT OR IGNORE INTO employees
                (emp_id, name, manager_id, status)
                VALUES (?, ?, ?, 'Active')
            """, initial_employees)

    # GET ACTIVE EMPLOYEES

    def get_employees(self):

        with self.connect() as connection:
            rows = connection.execute("""
                SELECT emp_id, name, manager_id
                FROM employees
                WHERE status = 'Active'
                ORDER BY emp_id
            """).fetchall()

        return {
            emp_id: (name, manager_id)
            for emp_id, name, manager_id in rows
        }

    # GET ALL EMPLOYEES

    def get_all_employees(self):

        with self.connect() as connection:
            rows = connection.execute("""
                SELECT emp_id, name, manager_id, status
                FROM employees
                ORDER BY emp_id
            """).fetchall()

        return [
            {
                "emp_id": emp_id,
                "name": name,
                "manager_id": manager_id,
                "status": status
            }
            for emp_id, name, manager_id, status in rows
        ]

    # CHECK WHETHER A MANAGER CREATES A CYCLE

    def is_manager_or_self(self, employee_id, possible_manager_id):

        employees = self.get_employees()
        visited = set()
        current = employee_id

        while current is not None:

            if current in visited or current not in employees:
                return False

            visited.add(current)

            if current == possible_manager_id:
                return True

            current = employees[current][1]

        return False

    # ADD EMPLOYEE

    def add_employee(self, emp_id, name, manager_id):

        emp_id = emp_id.strip().upper()
        name = name.strip()

        manager_id = (
            manager_id.strip().upper()
            if manager_id else None
        )

        if not emp_id or not name:
            return False, "Employee ID and name are required."

        if manager_id == emp_id:
            return False, "An employee cannot be their own manager."

        employees = self.get_employees()

        if emp_id in employees:
            return False, "Employee ID already exists."

        if manager_id is not None and manager_id not in employees:
            return False, "Manager does not exist or has resigned."

        try:
            with self.connect() as connection:
                connection.execute("""
                    INSERT INTO employees
                    (emp_id, name, manager_id, status)
                    VALUES (?, ?, ?, 'Active')
                """, (emp_id, name, manager_id))

        except sqlite3.IntegrityError:
            return False, "Invalid employee or manager relationship."

        return True, "Employee added successfully."

    # FIND REPORTING PATH

    def get_reporting_path(self, emp_id):

        employees = self.get_employees()

        if emp_id not in employees:
            return None

        path = []
        visited = set()
        current = emp_id

        while current is not None:

            if current in visited or current not in employees:
                return None

            visited.add(current)

            name, manager_id = employees[current]
            path.append(name)

            current = manager_id

        return path

    # DETECT CYCLES

    def has_cycle(self):

        employees = self.get_employees()

        for emp_id in employees:

            visited = set()
            current = emp_id

            while current is not None:

                if current in visited or current not in employees:
                    return True

                visited.add(current)
                current = employees[current][1]

        return False

    # VERIFY PARTIAL ORDER

    def verify_partial_order(self):

        employees = self.get_employees()
        ids = list(employees.keys())

        relation = set()

        for employee in ids:

            current = employee
            visited = set()

            while current is not None:

                if current in visited or current not in employees:
                    break

                visited.add(current)
                relation.add((employee, current))

                current = employees[current][1]

        # REFLEXIVITY

        reflexive = all(
            (employee, employee) in relation
            for employee in ids
        )

        # ANTISYMMETRY

        antisymmetric = all(
            (a, b) not in relation
            for a, b in relation
            if a != b and (b, a) in relation
        )

        # TRANSITIVITY

        transitive = all(
            (a, c) in relation
            for a, b in relation
            for x, c in relation
            if b == x
        )

        return {
            "reflexive": reflexive,
            "antisymmetric": antisymmetric,
            "transitive": transitive,
            "is_partial_order": (
                reflexive and antisymmetric and transitive
            )
        }

    # RESIGN EMPLOYEE

    def resign_employee(self, emp_id, replacement_manager_id=None):

        emp_id = emp_id.strip().upper()

        replacement_manager_id = (
            replacement_manager_id.strip().upper()
            if replacement_manager_id else None
        )

        employees = self.get_employees()

        if emp_id not in employees:
            return False, "Active employee not found."

        direct_reports = [
            employee_id
            for employee_id, details in employees.items()
            if details[1] == emp_id
        ]

        if direct_reports and not replacement_manager_id:
            return False, "Please select a replacement manager."

        if replacement_manager_id:

            if replacement_manager_id not in employees:
                return False, "Replacement manager is not active."

            if replacement_manager_id == emp_id:
                return False, "An employee cannot replace themselves."

            if self.is_manager_or_self(
                replacement_manager_id, emp_id
            ):
                return False, "Choose a manager outside this employee's team."

        try:
            with self.connect() as connection:

                for employee_id in direct_reports:
                    connection.execute("""
                        UPDATE employees
                        SET manager_id = ?
                        WHERE emp_id = ?
                    """, (replacement_manager_id, employee_id))

                connection.execute("""
                    UPDATE employees
                    SET status = 'Resigned'
                    WHERE emp_id = ?
                """, (emp_id,))

        except sqlite3.IntegrityError:
            return False, "Could not complete employee reassignment."

        return True, "Employee marked as resigned successfully."
