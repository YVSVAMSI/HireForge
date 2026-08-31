import re

with open('frontend/src/components/student/StudentDashboard.js', 'r') as f:
    content = f.read()

# Replace setApplications state initialization
old_str = "const [applications, setApplications] = useState([]);"
new_str = """const [applications, setApplications] = useState(() => {
    const saved = localStorage.getItem("cp_mock_applications");
    return saved ? JSON.parse(saved) : [];
  });

  useEffect(() => {
    localStorage.setItem("cp_mock_applications", JSON.stringify(applications));
  }, [applications]);"""

content = content.replace(old_str, new_str)

with open('frontend/src/components/student/StudentDashboard.js', 'w') as f:
    f.write(content)

print("Added localStorage persistence.")
