import re

with open("src/components/student/UploadResume.js", "r") as f:
    content = f.read()

# Add onDataReceived to props
content = content.replace("export default function UploadResume({ onUploaded }) {", "export default function UploadResume({ onUploaded, onDataReceived }) {")

# Call onDataReceived when data is set
replacement = r'''      setTimeout(() => {
        setProfileData(res.data);
        if (onDataReceived) onDataReceived(res.data);
        setStatus("ready");
      }, 500);'''
content = re.sub(r'setTimeout\(\(\) => \{\s*setProfileData\(res\.data\);\s*setStatus\("ready"\);\s*\}, 500\);', replacement, content)

with open("src/components/student/UploadResume.js", "w") as f:
    f.write(content)
