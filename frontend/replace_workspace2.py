import re
with open("src/pages/Workspace.js", "r") as f:
    content = f.read()

# Remove Reset button completely
content = re.sub(
    r'<button\s*onClick=\{onReset\}.*?</button>', 
    '', 
    content, 
    flags=re.DOTALL
)

with open("src/pages/Workspace.js", "w") as f:
    f.write(content)
