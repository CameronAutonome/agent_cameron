from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class AgentFileError(Exception):
    pass


def _split_header_and_body(raw: str) -> tuple[list[str], str]:
    lines = raw.splitlines()
    header_lines: list[str] = []
    body_start = 0

    for idx, line in enumerate(lines):
        if line.strip().startswith("# Role"):
            body_start = idx
            break
        header_lines.append(line)
    else:
        body_start = len(lines)

    body = "\n".join(lines[body_start:]).lstrip("\n")
    return header_lines, body


def parse_agent_content(raw: str) -> dict[str, Any]:
    header_lines, body = _split_header_and_body(raw)
    data: dict[str, Any] = {
        "name": "",
        "description": "",
        "tools": [],
        "model": "",
        "temperature": "",
        "instructions_markdown": body,
    }

    in_tools = False
    for line in header_lines:
        stripped = line.strip()
        if not stripped:
            continue

        if stripped.startswith("#"):
            continue

        if stripped.startswith("tools:"):
            in_tools = True
            continue

        if in_tools and stripped.startswith("-"):
            tool_name = stripped[1:].strip().split("#", 1)[0].strip()
            if tool_name:
                data["tools"].append(tool_name)
            continue
        in_tools = False

        if ":" in stripped:
            key, value = stripped.split(":", 1)
            key = key.strip()
            value = value.strip()
            if key in {"name", "description", "model", "temperature"}:
                data[key] = value

    return data


def validate_agent_content(raw: str) -> tuple[bool, str]:
    parsed = parse_agent_content(raw)
    missing = [k for k in ("name", "description") if not parsed.get(k)]
    if missing:
        return False, f"Missing required header key(s): {', '.join(missing)}"

    if not parsed.get("instructions_markdown"):
        return False, "Missing markdown instructions body (e.g. '# Role: ...')."

    return True, "ok"


def _agent_file_to_record(path: Path, root: Path) -> dict[str, Any]:
    raw = path.read_text(encoding="utf-8")
    parsed = parse_agent_content(raw)
    return {
        "id": path.name.replace(".agent.", "").replace(".md", ""),
        "filename": path.name,
        "path": str(path.relative_to(root)),
        "name": parsed.get("name") or path.stem,
        "description": parsed.get("description", ""),
        "tools": parsed.get("tools", []),
        "model": parsed.get("model", ""),
    }


def list_agents(repo_root: Path, agents_dir_name: str = "agents") -> list[dict[str, Any]]:
    agents_dir = repo_root / agents_dir_name
    if not agents_dir.exists():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(agents_dir.glob(".agent.*.md")):
        records.append(_agent_file_to_record(path, repo_root))
    return records


def get_agent(repo_root: Path, agent_id: str, agents_dir_name: str = "agents") -> dict[str, Any]:
    path = repo_root / agents_dir_name / f".agent.{agent_id}.md"
    if not path.exists():
        raise FileNotFoundError(f"Agent '{agent_id}' not found")

    raw = path.read_text(encoding="utf-8")
    parsed = parse_agent_content(raw)
    return {
        "id": agent_id,
        "filename": path.name,
        "path": str(path.relative_to(repo_root)),
        "content": raw,
        "parsed": parsed,
    }


def backup_and_write_agent(
    repo_root: Path,
    agent_id: str,
    content: str,
    agents_dir_name: str = "agents",
) -> dict[str, Any]:
    path = repo_root / agents_dir_name / f".agent.{agent_id}.md"
    if not path.exists():
        raise FileNotFoundError(f"Agent '{agent_id}' not found")

    valid, reason = validate_agent_content(content)
    if not valid:
        raise AgentFileError(reason)

    backup_dir = repo_root / agents_dir_name / ".backup"
    backup_dir.mkdir(parents=True, exist_ok=True)

    from datetime import datetime

    ts = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    backup_file = backup_dir / f"{path.stem}.{ts}.bak.md"
    backup_file.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")

    path.write_text(content, encoding="utf-8")

    return {
        "backup_path": str(backup_file.relative_to(repo_root)),
        "agent": get_agent(repo_root, agent_id, agents_dir_name=agents_dir_name),
    }


def pretty_json(data: Any) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False)
