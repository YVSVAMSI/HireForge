import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Fix imports
content = content.replace('import React, { useState } from "react";', 'import React, { useState, useEffect } from "react";\nimport client from "../api/client";')

# Inject useEffect to load general resume if user is logged in
old_init = """  const [profileData, setProfileData] = useState(() => {
    const saved = localStorage.getItem("cp_home_analysis");
    return saved ? JSON.parse(saved) : null;
  });
  const [targetRole, setTargetRole] = useState("Backend Engineer");"""

new_init = """  const [profileData, setProfileData] = useState(() => {
    const saved = localStorage.getItem("cp_home_analysis");
    return saved ? JSON.parse(saved) : null;
  });
  
  useEffect(() => {
    if (user && !localStorage.getItem("cp_home_analysis")) {
      client.get("/student/me").then(res => {
        if (res.data?.resume) {
          setProfileData(res.data.resume);
        }
      }).catch(err => console.error("Failed to load general resume", err));
    }
  }, [user]);

  const [targetRole, setTargetRole] = useState("Backend Engineer");"""

content = content.replace(old_init, new_init)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)

print("Home updated with useEffect for general resume.")
