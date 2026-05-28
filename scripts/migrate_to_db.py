import re
from pathlib import Path
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from server.database import Base, UserProfile, ScheduleEntry, UniformRequirement, LifeEvent, init_db

def parse_bella_md(path: Path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Profile
    profile = {}
    nickname_match = re.search(r"- \*\*Nickname:\*\*\s*(.*)", content)
    grade_match = re.search(r"- \*\*Current Grade:\*\*\s*(.*)", content)
    if nickname_match: profile['nickname'] = nickname_match.group(1).strip()
    if grade_match: profile['grade'] = grade_match.group(1).strip()

    # Uniforms
    uniforms = {}
    uniform_section = re.search(r"## 👕 Uniform Requirements\n(.*?)##", content, re.S)
    if uniform_section:
        lines = uniform_section.group(1).strip().split('\n')
        for line in lines:
            match = re.search(r"- \*\*(.*?):\*\*\s*(.*)", line)
            if match:
                day = match.group(1).strip()
                req = match.group(2).strip()
                # Normalize day to Mon, Tue, etc.
                day_map = {"Monday": "Mon", "Tuesday": "Tue", "Wednesday": "Wed", "Thursday": "Thu", "Friday": "Fri"}
                uniforms[day_map.get(day, day)] = req

    # Events
    events = []
    events_section = re.search(r"## 📅 Important Events\n(.*?)##", content, re.S)
    if events_section:
        lines = events_section.group(1).strip().split('\n')
        for line in lines:
            match = re.search(r"- \*\*([\d-]+):\*\*\s*(.*)", line)
            if match:
                date_str = match.group(1).strip()
                desc = match.group(2).strip()
                try:
                    events.append({'date': datetime.strptime(date_str, '%Y-%m-%d'), 'desc': desc})
                except ValueError:
                    continue

    # Schedule Table
    schedule = []
    table_start_match = re.search(r"\| Day \| (.*?) \|\n", content)
    if table_start_match:
        cols = [c.strip() for c in table_start_match.group(1).split('|') if c.strip()]

        lines = content.splitlines()
        start_idx = -1
        for i, line in enumerate(lines):
            if "| Day |" in line:
                start_idx = i + 2 # Skip header and separator
                break

        if start_idx != -1:
            for i in range(start_idx, len(lines)):
                line = lines[i].strip()
                if not line or line.startswith("##"):
                    break

                parts = [p.strip() for p in line.split('|') if p.strip()]
                if not parts: continue

                day = parts[0].replace('**', '').strip()
                # Normalize day
                day_map = {"Monday": "Mon", "Tuesday": "Tue", "Wednesday": "Wed", "Thursday": "Thu", "Friday": "Fri"}
                day = day_map.get(day, day)

                for j in range(1, len(parts)):
                    if j-1 < len(cols):
                        subject = parts[j]
                        start_time = cols[j-1]
                        schedule.append({'day': day, 'start': start_time, 'subject': subject})

    return profile, uniforms, events, schedule

def migrate():
    db_path = Path("server/cameron.db")
    Session = init_db(db_path)
    session = Session()

    try:
        # 1. User Profile
        bella_path = Path("BELLA.md")
        if not bella_path.exists():
            print("BELLA.md not found, skipping...")
            return

        profile_data, uniforms_data, events_data, schedule_data = parse_bella_md(bella_path)

        user = UserProfile(
            name="Bella",
            nickname=profile_data.get('nickname', 'Bella'),
            current_grade=profile_data.get('grade')
        )
        session.add(user)
        session.flush() # Get user.id

        # 2. Uniforms
        for day, req in uniforms_data.items():
            uniform = UniformRequirement(user_id=user.id, day_of_week=day, uniform_type=req)
            session.add(uniform)

        # 3. Schedule
        for entry in schedule_data:
            sched = ScheduleEntry(
                user_id=user.id,
                day_of_week=entry['day'],
                start_time=entry['start'],
                subject=entry['subject']
            )
            session.add(sched)

        # 4. Events
        for event in events_data:
            life_event = LifeEvent(
                user_id=user.id,
                event_date=event['date'],
                description=event['desc']
            )
            session.add(life_event)

        session.commit()
        print(f"Successfully migrated data for {user.name} from BELLA.md")

    except Exception as e:
        session.rollback()
        print(f"Migration failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

if __name__ == "__main__":
    migrate()
