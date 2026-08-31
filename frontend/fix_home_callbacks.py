import re

with open("src/pages/Home.js", "r") as f:
    content = f.read()

# Replace handleUploaded to navigate
handle_replace = r'''  const handleUploaded = (newData) => { 
    navigate("/workspace");
  };'''
content = re.sub(r'const handleUploaded = \(newData\) => \{ setProfileData\(newData\); \};', handle_replace, content)

# Add onDataReceived to WorkflowSection
content = content.replace("<WorkflowSection onUploaded={handleUploaded} />", "<WorkflowSection onUploaded={handleUploaded} onDataReceived={setProfileData} />")

# Modify WorkflowSection definition to accept onDataReceived
content = content.replace("function WorkflowSection({ onUploaded }) {", "function WorkflowSection({ onUploaded, onDataReceived }) {")

# Pass onDataReceived to UploadResume inside WorkflowSection
content = content.replace("<UploadResume onUploaded={onUploaded} />", "<UploadResume onUploaded={onUploaded} onDataReceived={onDataReceived} />")

with open("src/pages/Home.js", "w") as f:
    f.write(content)
