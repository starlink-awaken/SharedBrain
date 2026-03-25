"""
B-OS Plugin SDK

Official SDK for developing SharedBrain B-OS plugins.
"""

__version__ = "1.0.0"
__author__ = "SharedBrain Team"

from bos_plugin_sdk.plugin import BosPlugin
from bos_plugin_sdk.context import PluginContext

__all__ = ["BosPlugin", "PluginContext", "__version__"]
