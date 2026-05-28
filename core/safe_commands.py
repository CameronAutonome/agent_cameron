"""
Safe Commands Whitelist.
This file defines the strict policy of what the agent is allowed to change in the system state.
Any action NOT defined here will be rejected by the ActionHandler.
"""

# Allowed actions the agent can request
ALLOWED_ACTIONS = {
    "UPDATE_CONTEXT": {"keys": ["project_goal", "user_style", "important_rules"]},
    "ADD_PREFERENCE": {"keys": ["response_style", "forbidden_topics", ...]},
    "ADD_LESSON": {},
    "CREATE_SUMMARY": {},
    "UPDATE_FILE": {"allowed_files": ["context.md", "preferences.md", "lessons_learned.md"]}
}

# Map of permitted actions
# Format: "action_name": { "category": "state_category", "required": ["param1", "param2"], "description": "..." }
SAFE_COMMANDS = {
    # --- Profile Management ---
    "update_profile": {
        "category": "profile",
        "required": [], # Parameters are optional for profile updates
        "description": "Updates the user's profile (nickname or grade)."
    },

    # --- Uniform Management ---
    "set_uniform": {
        "category": "uniforms",
        "required": ["day", "type"],
        "description": "Sets the required uniform for a specific day of the week."
    },

    # --- Life Events Management ---
    "add_event": {
        "category": "events",
        "required": ["date", "description"],
        "description": "Adds a new life event to the schedule."
    },

    # --- Core Memory Management ---
    "add_core_memory": {
        "category": "memory",
        "required": ["topic", "content"],
        "description": "Adds a new distilled insight to the long-term core memory."
    },
}
