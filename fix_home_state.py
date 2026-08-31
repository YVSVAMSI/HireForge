import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Replace profileData state
old_state = "const [profileData, setProfileData] = useState(null);"
new_state = """const [profileData, setProfileData] = useState(() => {
    const saved = localStorage.getItem("cp_home_analysis");
    return saved ? JSON.parse(saved) : null;
  });"""
content = content.replace(old_state, new_state)

# Replace handleUploaded
old_handle = """  const handleUploaded = (newData) => { 
    navigate("/workspace");
  };"""
new_handle = """  const handleUploaded = (newData) => { 
    setProfileData(newData);
    localStorage.setItem("cp_home_analysis", JSON.stringify(newData));
  };"""
content = content.replace(old_handle, new_handle)

# Remove Applications tab from Home
old_tabs = '["Overview", "Resume Fit", "Skill Evidence", "Practice", "7-Day Plan", "Applications", "Recruiter View"]'
new_tabs = '["Overview", "Resume Fit", "Skill Evidence", "Practice", "7-Day Plan", "Recruiter View"]'
content = content.replace(old_tabs, new_tabs)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
