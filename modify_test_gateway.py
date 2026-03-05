import re

with open("organs/D-Gateway/organs/api_gateway.py", "r") as f:
    content = f.read()

# Add logging inside handshake_handler
old_handshake = 'except Exception as e:\n            return APIResponse.error(str(e), status_code=500)'
new_handshake = 'except Exception as e:\n            import traceback\n            traceback.print_exc()\n            return APIResponse.error(str(e), status_code=500)'

content = content.replace(old_handshake, new_handshake)

with open("organs/D-Gateway/organs/api_gateway.py", "w") as f:
    f.write(content)
