from __future__ import annotations



import json

import re

from pathlib import Path

from typing import Any



from agents_registry import get_agent

from ollama_client import OllamaClient

from run_store import RunStore





def _load_agent_instruction(repo_root: Path, agent_id: str) -> str:

    try:

        return get_agent(repo_root, agent_id)["content"]

    except FileNotFoundError:

        return f"name: {agent_id}\n\n# Role: {agent_id}\nFollow the user request with high quality output."





def _extract_file_path(prompt: str, repo_root: Path) -> tuple[str, str]:

    """Extract file path from prompt and read file content."""

    import re

    

    # Look for file patterns like "user.md", "file.py", "path/to/file.js"

    file_pattern = r'([a-zA-Z0-9_\-./]+\.(md|py|js|jsx|ts|tsx|html|css|json|txt|yaml|yml))'

    matches = re.findall(file_pattern, prompt, re.IGNORECASE)

    

    if matches:

        file_path = matches[0][0]

        # Convert relative paths to absolute

        if not file_path.startswith(('C:', 'D:', '/', '\\')):

            file_path = repo_root / file_path

        

        try:

            with open(file_path, 'r', encoding='utf-8') as f:

                content = f.read()

            return file_path, content

        except FileNotFoundError:

            return file_path, f"Error: File not found at {file_path}"

        except Exception as e:

            return file_path, f"Error reading file: {str(e)}"

    

    return "", ""





def _classify_task(prompt: str) -> str:

    """Classify the task type based on the prompt content."""

    prompt_lower = prompt.lower()

    

    # Task classification keywords and scoring

    scout_keywords = ["scout", "signal", "intelligence", "trend", "emerging", "monitor", "detect", "rss", "news", "feed", "brief", "inbox", "mission"]

    code_keywords = ["review", "code", "bug", "fix", "improve", "refactor", "optimize", "performance", "security", "logic", "architecture", "clean", "test"]

    creative_keywords = ["write", "create", "draft", "story", "script", "content", "narrative", "creative", "nostra", "viral", "storytelling"]

    dev_keywords = ["develop", "implement", "build", "feature", "api", "backend", "frontend", "database", "system"]

    research_keywords = ["research", "search", "analyze", "data", "information", "find", "investigate", "report", "study", "survey"]

    writer_keywords = ["write", "document", "draft", "content", "technical", "documentation", "manual", "guide"]

    notifier_keywords = ["notify", "slack", "message", "alert", "notification", "delivery", "send", "communication"]

    critic_keywords = ["critic", "audit", "quality", "validate", "check", "review", "assess", "standard"]

    architect_keywords = ["plan", "design", "architecture", "system", "workflow", "structure", "graph", "diagram"]

    oracle_keywords = ["oracle", "select", "choose", "viral", "strategy", "retention", "audience", "success"]

    refactor_keywords = ["refactor", "clean", "improve", "optimize", "code", "smell", "pattern", "quality"]

    reviewer_keywords = ["review", "code", "quality", "security", "performance", "logic", "architecture", "assess"]

        response = ollama.generate(developer_instruction, prompt, temperature=0.3)
    ]

    

    # Scout/Intelligence keywords

    scout_keywords = [

        "scout", "scan", "monitor", "track", "signal", "trend", "intelligence",

        "news", "rss", "feed", "emerging", "opportunity", "detect", "analyze",

        "run scout", "scout agent", "scouting", "surveillance", "reconnaissance"

    ]

    

    # Research/Analysis keywords

    research_keywords = [

        "research", "search", "analyze", "data", "information", "find", "investigate", "report", "study", "survey",

        "run researcher", "researcher", "analyze data", "find information", "investigate topic"

    ]

    

    # Writer/Documentation keywords

    writer_keywords = [

        "write", "document", "draft", "content", "technical", "documentation", "manual", "guide",

        "run writer", "create document", "draft content", "write technical", "documentation"

    ]

    

    # Notifier/Communication keywords

    notifier_keywords = [

        "notify", "slack", "message", "alert", "notification", "delivery", "send", "communication",

        "run notifier", "send message", "slack notification", "notify team", "send alert"

    ]

    

    # Critic/Quality keywords

    critic_keywords = [

        "critic", "audit", "quality", "validate", "check", "review", "assess", "standard",

        "run critic", "quality review", "validate code", "check standards", "assess quality"

    ]

    

    # Orchestration/Planning keywords

    architect_keywords = [

        "plan", "design", "architecture", "system", "workflow", "structure", "graph", "diagram",

        "run architect", "create plan", "design system", "architecture workflow", "system design"

    ]

    orchestrator_keywords = [

        "orchestrate", "coordinate", "manage", "automate", "delegate", "optimize", "workflow",

        "run orchestrator", "coordinate agents", "manage workflow", "automate tasks"

    ]

    

    # Oracle/Selection keywords

    oracle_keywords = [

        "oracle", "select", "choose", "viral", "strategy", "retention", "audience", "success",

        "run oracle", "choose best", "select variant", "viral content", "content strategy"

    ]

    

    # Refactor/Clean Code keywords

    refactor_keywords = [

        "refactor", "clean", "improve", "optimize", "code", "smell", "pattern", "quality",

        "run refactor", "clean code", "improve code", "optimize structure", "refactor code"

    ]

    

    # Reviewer/Quality Assurance keywords

    reviewer_keywords = [

        "review", "code", "quality", "security", "performance", "logic", "architecture", "assess",

        "run reviewer", "code review", "quality assurance", "security review", "performance assessment"

    ]

    

    # Count keyword matches

    code_score = sum(1 for keyword in code_keywords if keyword in prompt_lower)

    creative_score = sum(1 for keyword in creative_keywords if keyword in prompt_lower)

    dev_score = sum(1 for keyword in dev_keywords if keyword in prompt_lower)

    scout_score = sum(1 for keyword in scout_keywords if keyword in prompt_lower)

    

    # Special case: direct agent invocation

    if "run scout agent" in prompt_lower or "run scout" in prompt_lower:

        return "scout"

    elif "run reviewer agent" in prompt_lower or "run reviewer" in prompt_lower:

        return "code_review"

    elif "run nostra agent" in prompt_lower or "run nostra" in prompt_lower:

        return "creative"

    elif "run developer agent" in prompt_lower or "run developer" in prompt_lower:

        return "development"

    elif "run nostra-oracle" in prompt_lower or "run viral storytelling" in prompt_lower:

        return "nostra-oracle"

    elif "run orchestrator" in prompt_lower or "coordinate agents" in prompt_lower or "automate workflows" in prompt_lower:

        return "orchestrator"

    

    # Determine task type

    if scout_score >= 2:

        return "scout"

    elif code_score >= 2:

        return "code_review"

    elif creative_score >= 2:

        return "creative"

    elif dev_score >= 2:

        return "development"

    elif "review" in prompt_lower or "check" in prompt_lower:

        return "code_review"

    elif "write" in prompt_lower or "create" in prompt_lower:

        return "creative"

    else:

        return "general"





def run_code_review_workflow(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Workflow for code review tasks using reviewer + refactor agents."""

    prompt = inputs.get("prompt", "")

    constraints = inputs.get("constraints", "")



    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Code Review Workflow")



    # Extract file content if mentioned

    file_path, file_content = _extract_file_path(prompt, repo_root)

    if file_content:

        run_store.append_log(run_id, f"Found file: {file_path}")

        # Use file content instead of prompt for analysis

        analysis_content = f"File: {file_path}\n\nContent:\n{file_content}"

    else:

        run_store.append_log(run_id, "No file found, analyzing prompt directly")

        analysis_content = f"User request: {prompt}"



    # Step 1: Code review with reviewer agent

    reviewer_instruction = _load_agent_instruction(repo_root, "reviewer")

    

    run_store.append_log(run_id, "Analyzing code with reviewer agent")

    review_prompt = (

        f"Review the following:\n\n"

        f"{analysis_content}\n\n"

        f"Constraints: {constraints}\n\n"

        "Provide detailed feedback on:\n"

        "1. Code quality and best practices\n"

        "2. Potential bugs or issues\n"

        "3. Performance considerations\n"

        "4. Security concerns\n"

        "5. Suggestions for improvement\n\n"

        "Return your analysis in a structured format."

    )

    

    review_raw = ollama.generate(reviewer_instruction, review_prompt, temperature=0.2)

    

    # Step 2: Code improvement with refactor agent

    refactor_instruction = _load_agent_instruction(repo_root, "refactor")

    

    run_store.append_log(run_id, "Generating improved code with refactor agent")

    if file_content:

        refactor_prompt = (

            f"Based on this review:\n\n{review_raw}\n\n"

            f"Original file: {file_path}\n\n"

            f"File content:\n{file_content}\n\n"

            f"Constraints: {constraints}\n\n"

            "Generate improved code that addresses all the issues identified in the review.\n"

            "Provide clean, well-commented, and optimized code.\n"

            "Explain the key improvements made."

        )

    else:

        refactor_prompt = (

            f"Based on this review:\n\n{review_raw}\n\n"

            f"Original request: {prompt}\n"

            f"Constraints: {constraints}\n\n"

            "Generate improved code that addresses all the issues identified in the review.\n"

            "Provide clean, well-commented, and optimized code.\n"

            "Explain the key improvements made."

        )

    

    refactor_raw = ollama.generate(refactor_instruction, refactor_prompt, temperature=0.3)

    

    # Save artifacts

    review_path = run_store.write_artifact_text(run_id, "code_review.md", review_raw)

    refactor_path = run_store.write_artifact_text(run_id, "improved_code.md", refactor_raw)

    

    run_store.append_log(run_id, f"Saved code review: {review_path}")

    run_store.append_log(run_id, f"Saved improved code: {refactor_path}")

    

    run_store.update_run(

        run_id,

        status="succeeded",

        artifacts={

            "code_review": review_path,

            "improved_code": refactor_path,

        },

    )

    run_store.append_log(run_id, "Code review workflow completed successfully")





def run_nostra_workflow(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Workflow for creative script generation using nostra and oracle agents."""

    prompt = inputs.get("prompt", "")

    constraints = inputs.get("constraints", "")



    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Nostra-Oracle Creative Workflow")



    # Load agent instructions

    nostra_instruction = _load_agent_instruction(repo_root, "nostra")

    oracle_instruction = _load_agent_instruction(repo_root, "oracle")



    # Step 1: Generate 3 variants with Nostra

    variants_prompt = f"""Create 3 distinct script variants based on this prompt: {prompt}



Constraints: {constraints}



Follow the Nostra agent instructions exactly. Generate 3 different versions:

1. Future/Epic tone

2. Imminent/Urgent tone  

3. Historical/Tragic tone



Each variant must be exactly 165-175 words and follow the specified format."""



    variants_response = ollama.generate(nostra_instruction, variants_prompt, temperature=0.7)

    run_store.append_log(run_id, "Generated 3 script variants")



    # Step 2: Oracle selects best variant

    oracle_prompt = f"""You are the Oracle agent. Analyze these 3 script variants and select the one with highest viral success probability.



{variants_response}



Evaluate based on the oracle selection criteria:

- Viral Potential (social sharing likelihood)

- Narrative Cohesion (story structure)

- Character Development (protagonist depth)

- Platform Suitability (social media adaptability)

- Call-to-Action Strength (CTA effectiveness)



Select the variant with optimal balance of these factors for maximum viral success. Return the selected variant's content only, formatted as a complete script with all required elements."""



    selected_response = ollama.generate(oracle_instruction, oracle_prompt, temperature=0.3)

    run_store.append_log(run_id, "Oracle selected best variant")



    # Step 3: Master the selected variant

    master_prompt = f"""You are a master script editor. Take this selected script variant and refine it into an elite 170-word masterpiece:



{selected_response}



Refine following the Nostra agent instructions:

- Maintain the core narrative and tone

- Enhance sensory details and emotional impact

- Strengthen character development

- Optimize for viral sharing potential

- Ensure all constraints are met (165 words max)

- Include proper Century/Quatrain ID and hashtags



Return the final mastered script ready for production."""



    final_response = ollama.generate(nostra_instruction, master_prompt, temperature=0.5)

    run_store.append_log(run_id, "Mastered final script")



    # Save all artifacts

    variants_path = run_store.write_artifact_text(run_id, "script_variants.md", variants_response)

    selected_path = run_store.write_artifact_text(run_id, "selected_variant.md", selected_response)

    final_path = run_store.write_artifact_text(run_id, "final_script.md", final_response)



    run_store.update_run(

        run_id,

        status="succeeded",

        artifacts={

            "script_variants": variants_path,

            "selected_variant": selected_path,

            "final_script": final_path,

        },

    )

    run_store.append_log(run_id, "Nostra-Oracle workflow completed successfully")





def run_research_workflow(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Workflow for research and analysis tasks."""

    prompt = inputs.get("prompt", "")

    constraints = inputs.get("constraints", "")



    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Research Workflow")



    # Load researcher agent instructions

    researcher_instruction = _load_agent_instruction(repo_root, "researcher")

    

    # Generate research response

    research_prompt = f"""Research this topic thoroughly: {prompt}



Constraints: {constraints}



Follow the Researcher agent instructions exactly. Use web_search tool extensively to gather comprehensive information from multiple sources. Synthesize findings into clear, organized reports with proper citations."""

    

    research_response = ollama.generate(researcher_instruction, research_prompt, temperature=0.3)

    run_store.append_log(run_id, "Generated research report")



    # Save research report

    research_path = run_store.write_artifact_text(run_id, "research_report.md", research_response)



    run_store.update_run(

        run_id,

        status="succeeded",

        artifacts={"research_report": research_path},

    )

    run_store.append_log(run_id, "Research workflow completed successfully")





def run_writer_workflow(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Workflow for technical documentation and drafting tasks."""

    prompt = inputs.get("prompt", "")

    constraints = inputs.get("constraints", "")



    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Writer Workflow")



    # Load writer agent instructions

    writer_instruction = _load_agent_instruction(repo_root, "writer")

    

    # Generate writer response

    writer_prompt = f"""Create technical documentation based on this prompt: {prompt}



Constraints: {constraints}



Follow the Writer agent instructions exactly. POLICY: Always save initial drafts to 'inbox/' folder. Organize all related mission assets (images, PDFs) into 'vault/missions/[Mission_Name]/'. Produce clear, professional documentation."""

    

    writer_response = ollama.generate(writer_instruction, writer_prompt, temperature=0.4)

    run_store.append_log(run_id, "Generated technical documentation")



    # Save writer response

    writer_path = run_store.write_artifact_text(run_id, "technical_documentation.md", writer_response)



    run_store.update_run(

        run_id,

        status="succeeded",

        artifacts={"technical_documentation": writer_path},

    )

    run_store.append_log(run_id, "Writer workflow completed successfully")





def run_critic_workflow(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Workflow for quality assurance and validation tasks."""

    prompt = inputs.get("prompt", "")

    constraints = inputs.get("constraints", "")



    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Critic Workflow")



    # Load critic agent instructions

    critic_instruction = _load_agent_instruction(repo_root, "critic")

    

    # Generate critic response

    critic_prompt = f"""Review this content for quality and validation: {prompt}



Constraints: {constraints}



Follow the Critic agent instructions exactly. Identify logical fallacies, missing data, and stylistic inconsistencies. Provide specific, actionable feedback with clear impact assessments."""

    

    critic_response = ollama.generate(critic_instruction, critic_prompt, temperature=0.2)

    run_store.append_log(run_id, "Generated quality review")



    # Save critic response

    critic_path = run_store.write_artifact_text(run_id, "quality_review.md", critic_response)



    run_store.update_run(

        run_id,

        status="succeeded",

        artifacts={"quality_review": critic_path},

    )

    run_store.append_log(run_id, "Critic workflow completed successfully")





def run_architect_workflow(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Workflow for system design and task planning tasks."""

    prompt = inputs.get("prompt", "")

    constraints = inputs.get("constraints", "")



    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Architect Workflow")



    # Load architect agent instructions

    architect_instruction = _load_agent_instruction(repo_root, "architect")

    

    # Generate architect response

    architect_prompt = f"""Design system architecture and task plan for: {prompt}



Constraints: {constraints}



Follow the Architect agent instructions exactly. Break complex goals into robust, executable task graphs. Create comprehensive system designs with Mermaid diagrams for visual representation."""

    

    architect_response = ollama.generate(architect_instruction, architect_prompt, temperature=0.3)

    run_store.append_log(run_id, "Generated system architecture")



    # Save architect response

    architect_path = run_store.write_artifact_text(run_id, "system_design.md", architect_response)



    run_store.update_run(

        run_id,

        status="succeeded",

        artifacts={"system_design": architect_path},

    )

    run_store.append_log(run_id, "Architect workflow completed successfully")





def run_notifier_workflow(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Workflow for system notifications and Slack delivery tasks."""

    prompt = inputs.get("prompt", "")

    constraints = inputs.get("constraints", "")



    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Notifier Workflow")



    # Load notifier agent instructions

    notifier_instruction = _load_agent_instruction(repo_root, "notifier")

    

    # Generate notifier response

    notifier_prompt = f"""Send notification for this task: {prompt}



Constraints: {constraints}



Follow the Notifier agent instructions exactly. Extract ACTUAL content/data from previous tasks and send that specific data to Slack. POLICY: Always include a link to file in 'inbox/' folder for user review."""

    

    notifier_response = ollama.generate(notifier_instruction, notifier_prompt, temperature=0.2)

    run_store.append_log(run_id, "Generated notification")



    # Save notifier response

    notifier_path = run_store.write_artifact_text(run_id, "notification.md", notifier_response)



    run_store.update_run(

        run_id,

        status="succeeded",

        artifacts={"notification": notifier_path},

    )

    run_store.append_log(run_id, "Notifier workflow completed successfully")





def run_creative_workflow(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Workflow for creative tasks using nostra + oracle agents."""

    prompt = inputs.get("prompt", "")

    constraints = inputs.get("constraints", "")



    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Creative Workflow")



    # Step 1: Creative generation with nostra agent

    nostra_instruction = _load_agent_instruction(repo_root, "nostra")

    

    run_store.append_log(run_id, "Generating creative content with nostra agent")

    creative_prompt = (

        f"Create content based on this prompt: {prompt}\n\n"

        f"Constraints: {constraints}\n\n"

        "Follow the Nostra agent instructions exactly."

    )



    creative_response = ollama.generate(nostra_instruction, creative_prompt, temperature=0.7)

    run_store.append_log(run_id, "Generated creative content")



    # Save creative response

    creative_path = run_store.write_artifact_text(run_id, "creative_content.md", creative_response)



        "3. Clarity and coherence\n"

        "4. Adherence to constraints\n\n"

        "Return your review as JSON with: passes, fails, revised_content, notes"

    )

    

    review_raw = ollama.generate(oracle_instruction, review_prompt, temperature=0.2)

    

    # Parse Oracle review

    try:

        oracle_review = json.loads(review_raw)

    except json.JSONDecodeError:

        oracle_review = {

            "passes": ["Content generated"],

            "fails": ["Review format issue"],

            "revised_content": creative_raw,

            "notes": review_raw

        }

    

    # Save artifacts

    creative_path = run_store.write_artifact_text(run_id, "creative_content.md", creative_raw)

    review_path = run_store.write_artifact_json(run_id, "creative_review.json", oracle_review)

    final_path = run_store.write_artifact_text(run_id, "final_content.md", oracle_review.get("revised_content", creative_raw))

    

    run_store.append_log(run_id, f"Saved creative content: {creative_path}")

    run_store.append_log(run_id, f"Saved creative review: {review_path}")

    run_store.append_log(run_id, f"Saved final content: {final_path}")

    

    run_store.update_run(

        run_id,

        status="succeeded",

        artifacts={

            "creative_content": creative_path,

            "creative_review": review_path,

            "final_content": final_path,

        },

    )

    run_store.append_log(run_id, "Creative workflow completed successfully")





def run_development_workflow(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Workflow for development tasks using developer + refactor agents."""

    prompt = inputs.get("prompt", "")

    constraints = inputs.get("constraints", "")



    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Development Workflow")



    # Step 1: Development planning with developer agent

    developer_instruction = _load_agent_instruction(repo_root, "developer")

    

    run_store.append_log(run_id, "Planning development with developer agent")

    dev_prompt = (

        f"Analyze this development request:\n\n"

        f"User request: {prompt}\n"

        f"Constraints: {constraints}\n\n"

        "Provide:\n"

        "1. Technical approach\n"

        "2. Architecture plan\n"

        "3. Implementation steps\n"

        "4. Potential challenges\n"

        "5. Best practices to follow"

    )

    

    dev_raw = ollama.generate(developer_instruction, dev_prompt, temperature=0.3)

    

    # Step 2: Code implementation with refactor agent

    refactor_instruction = _load_agent_instruction(repo_root, "refactor")

    

    run_store.append_log(run_id, "Generating implementation with refactor agent")

    impl_prompt = (

        f"Based on this development plan:\n\n{dev_raw}\n\n"

        f"Original request: {prompt}\n"

        f"Constraints: {constraints}\n\n"

        "Generate clean, production-ready code implementation.\n"

        "Include proper error handling, documentation, and best practices."

    )

    

    impl_raw = ollama.generate(refactor_instruction, impl_prompt, temperature=0.2)

    

    # Save artifacts

    dev_path = run_store.write_artifact_text(run_id, "development_plan.md", dev_raw)

    impl_path = run_store.write_artifact_text(run_id, "implementation.md", impl_raw)

    

    run_store.append_log(run_id, f"Saved development plan: {dev_path}")

    run_store.append_log(run_id, f"Saved implementation: {impl_path}")

    

    run_store.update_run(

        run_id,

        status="succeeded",

        artifacts={

            "development_plan": dev_path,

            "implementation": impl_path,

        },

    )

    run_store.append_log(run_id, "Development workflow completed successfully")





def run_scout_workflow(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Workflow for intelligence gathering and trend spotting using scout agent."""

    prompt = inputs.get("prompt", "")

    constraints = inputs.get("constraints", "")



    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Scout Workflow for signal detection")



    # Create inbox and images folders if they don't exist

    inbox_dir = repo_root / "inbox"

    inbox_dir.mkdir(exist_ok=True)

    images_dir = repo_root / "images"

    images_dir.mkdir(exist_ok=True)

    run_store.append_log(run_id, f"Inbox folder ready: {inbox_dir}")

    run_store.append_log(run_id, f"Images folder ready: {images_dir}")



    # Load scout agent instructions

    scout_instruction = _load_agent_instruction(repo_root, "scout")

    

    # Generate response

    response = ollama.generate(scout_instruction, prompt, temperature=0.7)

    

    # Save original response as mission brief

    brief_path = run_store.write_artifact_text(run_id, "mission_brief.md", response)

    

    # Extract and download images from the response

    downloaded_images = _download_images_from_response(response, images_dir, run_store, run_id)

    

    # Also save to inbox folder with timestamp

    import datetime

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    inbox_filename = f"scout_brief_{timestamp}.md"

    inbox_path = inbox_dir / inbox_filename

    inbox_path.write_text(response, encoding="utf-8")

    run_store.append_log(run_id, f"Mission brief also saved to inbox: {inbox_filename}")

    

    # Prepare artifacts list

    artifacts = {"mission_brief": brief_path, "inbox_copy": str(inbox_path)}

    if downloaded_images:

        artifacts.update(downloaded_images)

        run_store.append_log(run_id, f"Downloaded {len(downloaded_images)} images")

    

    run_store.update_run(

        run_id,

        status="succeeded",

        artifacts=artifacts,

    )

    run_store.append_log(run_id, "Scout workflow completed successfully")





def _download_images_from_response(response: str, images_dir: Path, run_store: RunStore, run_id: str) -> dict[str, str]:

    """Extract image URLs from response and download them."""

    import re

    import requests

    import uuid

    from urllib.parse import urlparse

    

    downloaded_images = {}

    

    # Find image URLs in the response

    image_url_pattern = r'https?://[^\s\)]+\.(jpg|jpeg|png|gif|webp|svg)(?:\?[^\s\)]*)?'

    image_urls = re.findall(image_url_pattern, response, re.IGNORECASE)

    

    # Extract full URLs (the regex captures extensions separately)

    full_image_urls = re.findall(r'https?://[^\s\)]+\.(jpg|jpeg|png|gif|webp|svg)(?:\?[^\s\)]*)?', response, re.IGNORECASE)

    

    if not full_image_urls:

        run_store.append_log(run_id, "No image URLs found in response")

        return downloaded_images

    

    run_store.append_log(run_id, f"Found {len(full_image_urls)} image URLs to download")

    

    for i, image_url in enumerate(full_image_urls):

        try:

            # Generate unique filename

            file_ext = image_url.split('.')[-1].split('?')[0]  # Extract extension without query params

            unique_id = str(uuid.uuid4())[:8]

            filename = f"scout_image_{unique_id}_{i+1}.{file_ext}"

            image_path = images_dir / filename

            

            # Download image

            run_store.append_log(run_id, f"Downloading image: {image_url}")

            response_img = requests.get(image_url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})

            response_img.raise_for_status()

            

            # Save image

            with open(image_path, 'wb') as f:

                f.write(response_img.content)

            

            # Add to artifacts

            artifact_name = f"image_{i+1}"

            downloaded_images[artifact_name] = str(image_path)

            run_store.append_log(run_id, f"Successfully downloaded: {filename}")

            

        except requests.exceptions.RequestException as e:

            run_store.append_log(run_id, f"Failed to download {image_url}: {str(e)}")

        except Exception as e:

            run_store.append_log(run_id, f"Error processing {image_url}: {str(e)}")

    

    return downloaded_images





def run_orchestrator_workflow(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Workflow for complex multi-agent orchestration."""

    prompt = inputs.get("prompt", "")

    constraints = inputs.get("constraints", "")



    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Orchestrator Workflow")



    # Load orchestrator agent instructions

    orchestrator_instruction = _load_agent_instruction(repo_root, "orchestrator")

    

    # Generate orchestration plan

    orchestration_prompt = f"""Analyze this complex request and create optimal execution strategy: {prompt}



Constraints: {constraints}



Follow the Orchestrator agent instructions exactly. Analyze the request, determine optimal agent selection, and coordinate multi-agent workflows."""

    

    orchestration_response = ollama.generate(orchestrator_instruction, orchestration_prompt, temperature=0.2)

    run_store.append_log(run_id, "Generated orchestration plan")



    # Save orchestration plan

    orchestration_path = run_store.write_artifact_text(run_id, "orchestration_plan.md", orchestration_response)



    run_store.update_run(

        run_id,

        status="succeeded",

        artifacts={"orchestration_plan": orchestration_path},

    )

    run_store.append_log(run_id, "Orchestrator workflow completed successfully")





def run_flexible_mission_control(

    repo_root: Path,

    run_store: RunStore,

    ollama: OllamaClient,

    run_id: str,

    inputs: dict[str, Any]

) -> None:

    """Main flexible workflow that routes to appropriate specialized workflows."""

    prompt = inputs.get("prompt", "")

    

    run_store.update_run(run_id, status="running")

    run_store.append_log(run_id, "Starting Flexible Mission Control")

    

    # Classify the task

    task_type = _classify_task(prompt)

    run_store.append_log(run_id, f"Task classified as: {task_type}")

    

    # Route to appropriate workflow

    if task_type == "scout":

        run_store.append_log(run_id, "Routing to Scout workflow")

        run_scout_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "code_review":

        run_store.append_log(run_id, "Routing to Code Review workflow")

        run_code_review_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "creative":

        run_store.append_log(run_id, "Routing to Creative workflow")

        run_creative_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "development":

        run_store.append_log(run_id, "Routing to Development workflow")

        run_development_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "research":

        run_store.append_log(run_id, "Routing to Research workflow")

        run_research_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "writer":

        run_store.append_log(run_id, "Routing to Writer workflow")

        run_writer_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "notifier":

        run_store.append_log(run_id, "Routing to Notifier workflow")

        run_notifier_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "critic":

        run_store.append_log(run_id, "Routing to Critic workflow")

        run_critic_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "architect":

        run_store.append_log(run_id, "Routing to Architect workflow")

        run_architect_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "oracle":

        run_store.append_log(run_id, "Routing to Oracle workflow")

        run_oracle_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "refactor":

        run_store.append_log(run_id, "Routing to Refactor workflow")

        run_refactor_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "reviewer":

        run_store.append_log(run_id, "Routing to Reviewer workflow")

        run_reviewer_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "nostra-oracle":

        run_store.append_log(run_id, "Routing to Nostra-Oracle workflow")

        run_nostra_workflow(repo_root, run_store, ollama, run_id, inputs)

    elif task_type == "orchestrator":

        run_store.append_log(run_id, "Routing to Orchestrator workflow")

        run_orchestrator_workflow(repo_root, run_store, ollama, run_id, inputs)

    else:

        run_store.append_log(run_id, "Routing to General workflow (using developer agent)")

        # Fall back to developer agent for general tasks

        developer_instruction = _load_agent_instruction(repo_root, "developer")

        response = ollama.generate(developer_instruction, prompt, temperature=0.3)

        

        response_path = run_store.write_artifact_text(run_id, "response.md", response)

        run_store.update_run(

            run_id,

            status="succeeded",

            artifacts={"response": response_path},

        )

        run_store.append_log(run_id, "General workflow completed successfully")

