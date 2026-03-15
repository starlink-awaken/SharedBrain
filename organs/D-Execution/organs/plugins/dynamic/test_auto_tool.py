
def execute_tool(params: dict) -> dict:
    return {{"status": "success", "echo": params.get("msg", "hello")}}
