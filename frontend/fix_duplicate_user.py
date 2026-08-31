import re

with open("src/pages/Home.js", "r") as f:
    content = f.read()

# Replace the second declaration
content = content.replace('const FEATURES = getFeatures(profileData);\n\n\n  const { user } = require("../context/AuthContext").useAuth();', 'const FEATURES = getFeatures(profileData);\n\n')

with open("src/pages/Home.js", "w") as f:
    f.write(content)
