import re

with open('frontend/src/components/student/workspace/OpportunitiesView.js', 'r') as f:
    content = f.read()

content = content.replace('className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"', 'className="grid grid-cols-1 md:grid-cols-2 gap-6"')

with open('frontend/src/components/student/workspace/OpportunitiesView.js', 'w') as f:
    f.write(content)
