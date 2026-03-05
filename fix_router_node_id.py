import re

with open("organs/D-Gateway/organs/cross_node_router.py", "r") as f:
    content = f.read()

content = content.replace("target_node[node_id]", "target_node['node_id']")

with open("organs/D-Gateway/organs/cross_node_router.py", "w") as f:
    f.write(content)
