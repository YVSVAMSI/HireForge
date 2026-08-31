with open('frontend/src/components/student/StudentDashboard.js', 'r') as f:
    content = f.read()

content = content.replace('const API_BASE = "http://127.0.0.1:8000/api";', 'const API_BASE = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000/api";')

with open('frontend/src/components/student/StudentDashboard.js', 'w') as f:
    f.write(content)
print("Fixed StudentDashboard.js")
