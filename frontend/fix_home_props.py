import re

with open("src/pages/Home.js", "r") as f:
    content = f.read()

# Replace the Home definition to define handleUploaded
home_def_search = r'export default function Home\(\{\s*onUploaded,\s*handleSeedMock,\s*loadingSeed\s*\}\)\s*\{'
home_def_replace = r'export default function Home({ handleSeedMock, loadingSeed }) {'
content = re.sub(home_def_search, home_def_replace, content)

# Add handleUploaded
if "const handleUploaded =" not in content:
    content = content.replace(
        "const FEATURES = getFeatures(profileData);",
        "const handleUploaded = (newData) => { setProfileData(newData); };\n  const FEATURES = getFeatures(profileData);"
    )

# Replace <WorkflowSection onUploaded={onUploaded} />
content = content.replace("<WorkflowSection onUploaded={onUploaded} />", "<WorkflowSection onUploaded={handleUploaded} />")

with open("src/pages/Home.js", "w") as f:
    f.write(content)
