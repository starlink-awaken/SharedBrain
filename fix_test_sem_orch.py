with open("organs/D-Execution/organs/semantic_orchestrator.py") as f:
    content = f.read()

# Make it gracefully handle when roles.db doesn't exist
new_init = """        try:
            from organs.D_Memory.organs.role_manager import RoleManager
            # Use the seeded roles DB in Z-Spore
            roles_db = os.path.join(_project_root, "nucleus/Z-Spore/seeds/roles.db")
            if os.path.exists(os.path.dirname(roles_db)):
                role_mgr = RoleManager(db_path=roles_db)
                self._matcher = CapabilityMatcher(role_mgr)
            else:
                self._matcher = CapabilityMatcher(None)
        except Exception:
            self._matcher = CapabilityMatcher(None) # Fallback"""

content = content.replace(
    """        try:
            from organs.D_Memory.organs.role_manager import RoleManager
            # Use the seeded roles DB in Z-Spore
            roles_db = os.path.join(_project_root, "nucleus/Z-Spore/seeds/roles.db")
            role_mgr = RoleManager(db_path=roles_db)
            self._matcher = CapabilityMatcher(role_mgr)
        except (ImportError, TypeError):
            self._matcher = CapabilityMatcher(None) # Fallback""",
    new_init,
)

with open("organs/D-Execution/organs/semantic_orchestrator.py", "w") as f:
    f.write(content)
