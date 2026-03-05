# output_reshaper.py
import re
from typing import Dict, Any

class OutputReshaper:
    """
    Cognitive Guardrails 核心组件: 动态输出整形器
    负责截断超长命令行输出，并生成结构化的认知启示 (Affordance)，防止大模型迷失。
    """
    
    MAX_TOKENS_ESTIMATE = 2000
    CHARS_PER_TOKEN = 4 # 粗略估算
    
    def __init__(self):
        self.max_chars = self.MAX_TOKENS_ESTIMATE * self.CHARS_PER_TOKEN

    def reshape(self, response: Dict[str, Any], cmd_executed: str) -> Dict[str, Any]:
        """对 ToolDispatcher 的返回结果进行整形"""
        data_str = str(response.get("data", ""))
        stderr_str = str(response.get("stderr", ""))
        
        # 性能优化：快速路径 (Fast Path)
        # 如果输出很短且执行成功，直接返回，跳过复杂的正则扫描
        if response.get("status") == "success" and len(data_str) < 1024 and not stderr_str:
            response["affordance"] = "Action completed successfully. Please proceed with your plan."
            return response

        # 1. 检查截断
        response["data"] = self._truncate(data_str)
        response["stderr"] = self._truncate(stderr_str)
        
        # 2. 生成启示 (Affordance)
        affordance = []
        
        # 针对特定命令的智能启发
        if "git" in cmd_executed:
            if "not a git repository" in stderr_str:
                affordance.append("This is not a git repository. Do you need to run 'git init' or 'cd' into the correct directory?")
            elif "Merge conflict" in data_str or "Merge conflict" in stderr_str:
                affordance.append("There are merge conflicts. You must resolve the files marked with conflicts and then run 'git add'.")
                
        if "python" in cmd_executed or "pytest" in cmd_executed:
            if "ModuleNotFoundError" in stderr_str:
                match = re.search(r"ModuleNotFoundError: No module named '(.+)'", stderr_str)
                if match:
                    affordance.append(f"Missing Python module: {match.group(1)}. Consider using 'pip install {match.group(1)}' or check PYTHONPATH.")
            elif "SyntaxError" in stderr_str:
                affordance.append("SyntaxError detected. Look closely at the file and line number mentioned in the traceback. Did you forget a colon or parenthesis?")
                
        if "ls" in cmd_executed or "cat" in cmd_executed:
            if "No such file or directory" in stderr_str:
                affordance.append("File not found. Try using 'ls -la' to verify the current directory contents or check if you are in the correct working directory.")

        # 如果命令失败但没有触发静态规则，给出一个通用建议
        if response.get("status") == "error" and not affordance:
            if len(stderr_str) > 0:
                affordance.append("The command failed. Read the stderr carefully. If the error is complex, consider breaking down the task into smaller probing commands.")
            else:
                affordance.append("The command exited with an error code but no stderr. Check if the command requires specific flags or inputs.")

        # TODO: 未来可在此处集成 Local LLM 对复杂堆栈进行二次提炼
        
        response["affordance"] = " | ".join(affordance) if affordance else "Action completed successfully. Please proceed with your plan."
        
        return response

    def _truncate(self, text: str) -> str:
        """如果文本过长，保留开头 15% 和结尾 25%，中间截断"""
        if not text or len(text) <= self.max_chars:
            return text
            
        head_chars = int(self.max_chars * 0.15)
        tail_chars = int(self.max_chars * 0.25)
        
        head = text[:head_chars]
        tail = text[-tail_chars:]
        
        omitted = len(text) - (head_chars + tail_chars)
        truncation_notice = f"\n\n... [COGNITIVE GUARDRAIL: Output truncated. {omitted} characters omitted for context safety] ...\n\n"
        
        return head + truncation_notice + tail

# 提供全局实例以便导入使用
Reshaper = OutputReshaper()
