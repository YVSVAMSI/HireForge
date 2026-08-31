import re

def tighten(filename):
    with open(filename, 'r') as f:
        content = f.read()
    
    # General margins/gaps
    content = content.replace('mt-6', 'mt-4')
    content = content.replace('gap-8', 'gap-6')
    content = content.replace('pt-6 pb-20', 'pt-4 pb-12')
    content = content.replace('rounded-xl', 'rounded-lg')
    content = content.replace('p-6', 'p-5')
    content = content.replace('p-8', 'p-6')
    content = content.replace('text-2xl', 'text-xl')
    content = content.replace('text-xl', 'text-lg')
    
    with open(filename, 'w') as f:
        f.write(content)

tighten('frontend/src/components/student/workspace/PreparationView.js')
tighten('frontend/src/components/student/workspace/ProgressView.js')
tighten('frontend/src/components/student/workspace/OpportunitiesView.js')
tighten('frontend/src/components/student/StudentDashboard.js')

print("Tightened workspace components")
