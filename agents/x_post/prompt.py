def get_full_prompt():
    """Returns the system prompt for the X_Post agent."""
    with open("agents/x_post/X_Post.md", "r", encoding="utf-8") as f:
        return f.read()
