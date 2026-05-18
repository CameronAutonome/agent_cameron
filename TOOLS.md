# TOOLS.md — Tool Registry

_This file defines the technical schemas, constraints, and operational logic for all tools available to the Cameron agents._

## 1. Retrieval & Search

### `web_search`
- **Description:** Performs a simulated search for real-time information.
- **Parameters:**
  - `query` (str): The search term.
- **Notes:** Currently simulated. Returns a list of keywords/frameworks related to the query.

### `document_reader`
- **Description:** Reads content from PDF or TXT files with chunking and page selection.
- **Parameters:**
  - `file_path` (str): Absolute or relative path to the file.
  - `start_page` (int, default=0): The starting page (0-indexed).
  - `end_page` (int, optional): The ending page. Defaults to total pages if not specified.
  - `max_chars` (int, default=10000): Maximum characters to extract to prevent context overflow.
- **Constraint:** Path normalization via `os.path.normpath` is mandatory.

### `doc_generator`
- **Description:** Creates a markdown document with structured content.
- **Parameters:**
  - `file_path` (str): Absolute or relative path to the file (appends `.md` if missing).
  - `content` (str): The markdown body of the document.
  - `title` (str, optional): An optional H1 title for the document.
- **Notes:** Automatically creates parent directories. Mandatory for the **Writer** agent.

### `graph_generator`
- **Description:** Generates a Mermaid diagram from structured syntax. Optionally persists it as a markdown file.
- **Parameters:**
  - `mermaid_code` (str): Valid Mermaid syntax (e.g., `graph TD`, `flowchart LR`).
  - `file_path` (str, optional): Saves diagram as a `.md` file if provided.
  - `title` (str, optional): Optional H1 title for the saved document.
- **Notes:** If no `file_path` is given, returns a preview string for inline display. Mandatory for the **Architect** agent.

## 2. Validation & Analysis

### `fact_checker`
- **Description:** Audits a specific claim against provided context.
- **Parameters:**
  - `claim` (str): The statement to verify.
  - `context` (str, optional): The reference text to verify the claim against.
- **Notes:** Provides a structured result including context length analysis.

## 3. Communication & Notifications

### `messenger`
- **Description:** Sends a message to a Slack channel via Webhook.
- **Parameters:**
  - `message` (str): The text content of the message.
  - `channel` (str, optional): The specific Slack channel (e.g., `#alerts`).
- **Notes:** Requires `SLACK_WEBHOOK_URL` to be configured in the environment.

## 4. Planned tools (status)

_All planned tools have been implemented. No pending items._

## 5. Operational Standards

- **Error Handling:** All tools must return a string starting with `Error:` if execution fails.
- **Path Handling:** Use absolute paths where possible. Agents must normalize all user-provided paths.
- **Chunking:** Large outputs must be truncated with a clear `[TRUNCATED]` marker to protect LLM context windows.
