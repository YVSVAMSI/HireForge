import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Make handleDataReceived update both state and localStorage
old_wf = "<WorkflowSection onUploaded={handleUploaded} onDataReceived={setProfileData} />"
new_wf = "<WorkflowSection onUploaded={handleUploaded} onDataReceived={(data) => { setProfileData(data); localStorage.setItem('cp_home_analysis', JSON.stringify(data)); }} profileData={profileData} />"
content = content.replace(old_wf, new_wf)

# Update WorkflowSection definition to accept profileData
old_def = "function WorkflowSection({ onUploaded, onDataReceived }) {"
new_def = "function WorkflowSection({ onUploaded, onDataReceived, profileData }) {"
content = content.replace(old_def, new_def)

# Show the uploaded resume info
old_up = """<UploadResume onUploaded={onUploaded} onDataReceived={onDataReceived} mode="analyze" />"""
new_up = """<UploadResume onUploaded={onUploaded} onDataReceived={onDataReceived} mode="analyze" />
              {profileData && (
                 <div style={{ marginTop: 24, padding: "12px 16px", backgroundColor: C.light, borderRadius: 12, fontSize: 14, color: C.black, fontWeight: 700, border: `1px solid ${C.light}` }}>
                   ✓ Currently analyzing: {profileData.filename || "Uploaded Resume"}
                 </div>
              )}"""
content = content.replace(old_up, new_up)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
