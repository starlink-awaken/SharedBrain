"""
Basic Plugin - A minimal B-OS plugin example.

This plugin demonstrates the basic structure of a B-OS plugin.
"""

from bos_plugin_sdk import BosPlugin


class BasicPlugin(BosPlugin):
    """A minimal plugin that returns a greeting."""

    plugin_id = "basic-plugin"
    plugin_version = "1.0.0"
    plugin_name = "Basic Plugin"
    plugin_description = "A minimal B-OS plugin example"
    plugin_author = "SharedBrain Team"
    plugin_tags = ["example", "basic", "tutorial"]
    plugin_capabilities = ["greeting"]

    def execute(self, **kwargs) -> dict:
        """
        Execute the plugin's primary functionality.

        Args:
            **kwargs: Optional parameters including:
                - name: Name to greet (default: "World")

        Returns:
            Dictionary with greeting message
        """
        name = kwargs.get("name", "World")
        return {
            "status": "success",
            "message": f"Hello, {name}!",
        }
