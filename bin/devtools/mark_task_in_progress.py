import sys

def mark_task(filepath, task_str):
    with open(filepath, 'r') as f:
        content = f.read()
    
    # 替换目标任务状态为 [~]
    new_content = content.replace(f"- [ ] Task: {task_str}", f"- [~] Task: {task_str}")
    
    with open(filepath, 'w') as f:
        f.write(new_content)

if __name__ == "__main__":
    mark_task("conductor/tracks/universal_storage_dal_20260306/plan.md", sys.argv[1])
