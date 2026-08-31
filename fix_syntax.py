import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

old_block = """            {user ? (
              <UploadResume onUploaded={onUploaded} onDataReceived={onDataReceived} mode="analyze" />
              {profileData && (
                 <div style={{ marginTop: 24, padding: "12px 16px", backgroundColor: C.light, borderRadius: 12, fontSize: 14, color: C.black, fontWeight: 700, border: `1px solid ${C.light}` }}>
                   ✓ Currently analyzing: {profileData.filename || "Uploaded Resume"}
                 </div>
              )}
            ) : ("""

new_block = """            {user ? (
              <>
                <UploadResume onUploaded={onUploaded} onDataReceived={onDataReceived} mode="analyze" />
                {profileData && (
                   <div style={{ marginTop: 24, padding: "12px 16px", backgroundColor: C.light, borderRadius: 12, fontSize: 14, color: C.black, fontWeight: 700, border: `1px solid ${C.light}` }}>
                     ✓ Currently analyzing: {profileData.filename || "Uploaded Resume"}
                   </div>
                )}
              </>
            ) : ("""

content = content.replace(old_block, new_block)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
