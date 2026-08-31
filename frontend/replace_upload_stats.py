import re

with open("src/components/student/UploadResume.js", "r") as f:
    content = f.read()

# Replace hardcoded values with profileData
content = content.replace(">92%<", ">{profileData?.ats?.score || 0}%<")
content = content.replace(">24<", ">{profileData?.canonical?.length || 0}<")
content = content.replace(">4<", ">{profileData?.structured_profile?.projects?.length || 0}<")
content = content.replace(">2<", ">{profileData?.structured_profile?.experience?.length || 0}<")

with open("src/components/student/UploadResume.js", "w") as f:
    f.write(content)
