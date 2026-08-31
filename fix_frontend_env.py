import os

file_client = 'frontend/src/api/client.js'
with open(file_client, 'r') as f:
    content = f.read()
content = content.replace("const API_URL = 'http://localhost:8000/api';", "const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';")
with open(file_client, 'w') as f:
    f.write(content)

file_api = 'frontend/src/services/api.js'
if os.path.exists(file_api):
    with open(file_api, 'r') as f:
        content = f.read()
    content = content.replace('const API = axios.create({ baseURL: "http://localhost:8000/api" });', 'const API = axios.create({ baseURL: process.env.REACT_APP_API_URL || "http://localhost:8000/api" });')
    with open(file_api, 'w') as f:
        f.write(content)

file_footer = 'frontend/src/components/Footer.js'
if os.path.exists(file_footer):
    with open(file_footer, 'r') as f:
        content = f.read()
    content = content.replace('http://localhost:8000/docs', '/docs')
    content = content.replace('http://localhost:8000/health', '/health')
    with open(file_footer, 'w') as f:
        f.write(content)

print("Fixed frontend env variables")
