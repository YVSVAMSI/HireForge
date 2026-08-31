import re

with open('frontend/src/context/AuthContext.js', 'r') as f:
    content = f.read()

old_logout = """        } finally {
            localStorage.removeItem('access_token');
            setUser(null);
            window.location.href = '/login';
        }"""

new_logout = """        } finally {
            localStorage.removeItem('access_token');
            localStorage.removeItem('cp_home_analysis');
            localStorage.removeItem('cp_mock_applications');
            setUser(null);
            window.location.href = '/login';
        }"""

content = content.replace(old_logout, new_logout)

with open('frontend/src/context/AuthContext.js', 'w') as f:
    f.write(content)

print("Logout updated")
