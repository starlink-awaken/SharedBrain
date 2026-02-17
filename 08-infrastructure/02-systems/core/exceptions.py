"""
自定义异常类 - SharedBrain 系统专用

定义了系统各组件使用的异常层次结构，提供精确的错误处理和诊断。
"""

from typing import Optional


class SharedBrainError(Exception):
    """SharedBrain 系统基础异常类。
    
    所有 SharedBrain 特定的异常都应该继承自这个类。
    """
    pass


class ModuleLoadError(SharedBrainError):
    """模块加载失败异常。
    
    当动态加载模块失败时抛出。
    
    Attributes:
        module_name: 尝试加载的模块名
        symbol: 尝试获取的符号名
        original_error: 原始异常对象
    """
    
    def __init__(
        self, 
        module_name: str, 
        symbol: Optional[str] = None,
        original_error: Optional[Exception] = None
    ):
        self.module_name = module_name
        self.symbol = symbol
        self.original_error = original_error
        
        if symbol:
            msg = f"Failed to load symbol '{symbol}' from module '{module_name}'"
        else:
            msg = f"Failed to load module '{module_name}'"
            
        if original_error:
            msg += f": {original_error}"
            
        super().__init__(msg)


class ConfigurationError(SharedBrainError):
    """配置错误异常。
    
    当配置文件缺失、格式错误或配置值无效时抛出。
    """
    pass


class GovernanceViolation(SharedBrainError):
    """治理违规异常。
    
    当操作违反 R/T/I 约束或治理规则时抛出。
    """
    pass


class StateCorruptionError(SharedBrainError):
    """状态损坏异常。
    
    当检测到系统状态不一致或数据损坏时抛出。
    """
    pass


class ResourceExhaustedError(SharedBrainError):
    """资源耗尽异常。
    
    当系统资源（内存、磁盘、文件句柄等）耗尽时抛出。
    """
    pass


class PulseError(SharedBrainError):
    """脉冲周期执行异常。
    
    当脉冲周期执行过程中发生错误时抛出。
    
    Attributes:
        phase: 失败的阶段（P1-P5）
        cycle_id: 周期标识符
    """
    
    def __init__(
        self,
        message: str,
        phase: Optional[str] = None,
        cycle_id: Optional[str] = None,
        original_error: Optional[Exception] = None
    ):
        self.phase = phase
        self.cycle_id = cycle_id
        self.original_error = original_error
        
        if phase:
            message = f"[{phase}] {message}"
        if cycle_id:
            message += f" (cycle: {cycle_id})"
            
        super().__init__(message)
