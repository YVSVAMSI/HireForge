with open("src/pages/Workspace.js", "r") as f:
    content = f.read()

content = content.replace("export default function Workspace({ resumeId, onReset }) {", "export default function Workspace() {")
content = content.replace("if (!resumeId) {", "if (false) {")
content = content.replace("<StudentDashboard resumeId={resumeId} onReset={onReset} />", "<StudentDashboard />")

with open("src/pages/Workspace.js", "w") as f:
    f.write(content)

with open("src/components/student/StudentDashboard.js", "r") as f:
    dash = f.read()

dash = dash.replace("export default function StudentDashboard({ resumeId, onReset }) {", "export default function StudentDashboard() {")
dash = dash.replace("if (resumeId) {", "if (true) {")

with open("src/components/student/StudentDashboard.js", "w") as f:
    f.write(dash)
