from __future__ import annotations
import re
import requests
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from server.messenger import MessengerClient, MessengerError
from server.quatrain_scraper import fetch_quatrain

def _enrich_with_quatrain_data(prompt: str) -> str:
    """Helper to fetch quatrain content and inject it into the prompt to prevent hallucination."""
    match = re.search(r"\b(C\d+Q\d+)\b", prompt, re.IGNORECASE)
    if match:
        ref = match.group(1).upper()
        try:
            data = fetch_quatrain(ref)
            return f"{prompt}\n\n[STRICT CONTEXT: NOSTRADAMUS SOURCE DATA FOR {ref}]\n{data.as_prompt_block()}\n\nNote: Use ONLY the source text above. Do not hallucinate different quatrain numbers or contents."
        except Exception:
            return prompt
    return prompt

def _load_agent_instruction(repo_root: Path, agent_id: str) -> str:
    """Loads agent instruction markdown and performs date injection."""
    path = repo_root / 'agents' / f'.agent.{agent_id}.md'
    if not path.exists():
        raise FileNotFoundError(f'Agent {agent_id} not found')

    content = path.read_text(encoding='utf-8')
    current_date = datetime.now().strftime("%B %d, %Y")
    content = content.replace("{{CURRENT_DATE}}", current_date)
    content = re.sub(r"May 13, 2026", current_date, content)

    return content

def _notify_completion(message: str) -> None:
    """Helper to send Slack notifications on workflow completion."""
    try:
        messenger = MessengerClient()
        if "error" in message.lower() or "failed" in message.lower():
            messenger.send_message(f"❌ {message}")
    except Exception as e:
        print(f"Failed to send Slack notification: {e}")

def _download_images_from_response(response: str, images_dir: Path, run_store: Any, run_id: str) -> dict[str, str]:
    """Extract image URLs from response and download them."""
    downloaded_images = {}
    image_url_pattern = r'https?://[^\s\)]+\.(?:jpg|jpeg|png|gif|webp|svg)(?:\?[^\s\)]*)?'
    full_image_urls = re.findall(image_url_pattern, response, re.IGNORECASE)
    if not full_image_urls:
        run_store.append_log(run_id, "No image URLs found in response")
        return downloaded_images
    run_store.append_log(run_id, f"Found {len(full_image_urls)} image URLs to download")
    for i, image_url in enumerate(full_image_urls):
        try:
            file_ext = image_url.split('.')[-1].split('?')[0]
            unique_id = str(uuid.uuid4())[:8]
            filename = f"scout_image_{unique_id}_{i+1}.{file_ext}"
            image_path = images_dir / filename
            run_store.append_log(run_id, f"Downloading image: {image_url}")
            response_img = requests.get(image_url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
            response_img.raise_for_status()
            with open(image_path, 'wb') as f:
                f.write(response_img.content)
            artifact_name = f"image_{i+1}"
            downloaded_images[artifact_name] = str(image_path)
            run_store.append_log(run_id, f"Successfully downloaded: {filename}")
        except Exception as e:
            run_store.append_log(run_id, f"Error processing {image_url}: {str(e)}")
    return downloaded_images
