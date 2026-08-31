import re

with open("src/components/student/StudentDashboard.js", "r") as f:
    content = f.read()

# Truncate education text
content = content.replace('{edu.text}', '{edu.text?.length > 120 ? edu.text.substring(0, 120) + "..." : edu.text}')

# Truncate internship text
content = content.replace('{intern.text}', '{intern.text?.length > 120 ? intern.text.substring(0, 120) + "..." : intern.text}')

with open("src/components/student/StudentDashboard.js", "w") as f:
    f.write(content)
