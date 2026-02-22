with open('08-infrastructure/02-systems/ui-1/README.md', 'r') as f:
    content = f.read()

content = content.replace('./DASHBOARD_IMPLEMENTATION_REPORT.md', './dashboard-implementation-report.md')

with open('08-infrastructure/02-systems/ui-1/README.md', 'w') as f:
    f.write(content)
print("Fixed ui-1/README.md")
