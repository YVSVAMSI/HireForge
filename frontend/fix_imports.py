import re

with open("src/components/student/StudentDashboard.js", "r") as f:
    content = f.read()

# Add imports
imports_to_add = """import { useAuth } from "../../context/AuthContext";
import client from "../../api/client";
"""

if "import { useAuth }" not in content:
    content = content.replace('import UploadResume from "./UploadResume";', 'import UploadResume from "./UploadResume";\n' + imports_to_add)

with open("src/components/student/StudentDashboard.js", "w") as f:
    f.write(content)
