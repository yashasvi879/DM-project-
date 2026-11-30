
from hierarchy import EmployeeHierarchy

# Create hierarchy object
company = EmployeeHierarchy()

print("===== EMPLOYEE HIERARCHY TEST =====")

# Test 1: Display employees
print("\n1. EMPLOYEE DATABASE")
for emp_id, details in company.get_employees().items():
    print(emp_id, "-", details)

# Test 2: Reporting path
print("\n2. REPORTING PATH")
path = company.get_reporting_path("E004")
print("Ananya Rao ->", " -> ".join(path))

# Test 3: Cycle detection
print("\n3. CYCLE DETECTION")
print("Cycle exists:", company.has_cycle())

# Test 4: Partial order
result = company.verify_partial_order()

for property_name, value in result.items():
    print(property_name, ":", value)
