import argparse
from pathlib import Path
from server.db_manager import DBManager

def main():
    parser = argparse.ArgumentParser(description="Cameron DB CLI - Manage Life-Sync data")
    subparsers = parser.add_subparsers(dest="command")

    # Profile
    profile_parser = subparsers.add_parser("profile", help="Manage user profile")
    profile_parser.add_argument("--name", type=str, help="User name")
    profile_parser.add_argument("--nickname", type=str, help="User nickname")
    profile_parser.add_argument("--grade", type=str, help="User grade")
    profile_parser.add_argument("--get", action="store_true", help="Get profile info")

    # Uniforms
    uniform_parser = subparsers.add_parser("uniform", help="Manage uniforms")
    uniform_parser.add_argument("--day", type=str, help="Day of week (e.g. Mon)")
    uniform_parser.add_argument("--type", type=str, help="Uniform type")
    uniform_parser.add_argument("--get", action="store_true", help="List all uniforms")


    # Schedule
    sched_parser = subparsers.add_parser("schedule", help="Manage schedule")
    sched_parser.add_argument("--day", type=str, help="Day of week")
    sched_parser.add_argument("--start", type=str, help="Start time")
    sched_parser.add_argument("--subject", type=str, help="Subject")
    sched_parser.add_argument("--get", action="store_true", help="List schedule")

    # Events
    event_parser = subparsers.add_parser("event", help="Manage life events")
    event_parser.add_argument("--date", type=str, help="Event date (YYYY-MM-DD)")
    event_parser.add_argument("--desc", type=str, help="Event description")
    event_parser.add_argument("--reminder", type=str, help="Reminder date (YYYY-MM-DD)")
    event_parser.add_argument("--get", action="store_true", help="List events")

    # Memory
    mem_parser = subparsers.add_parser("memory", help="Manage core memory")
    mem_parser.add_argument("--topic", type=str, help="Topic")
    mem_parser.add_argument("--content", type=str, help="Memory content")
    mem_parser.add_argument("--type", type=str, default="factual", help="Memory type")
    mem_parser.add_argument("--search", type=str, help="Search query")

    args = parser.parse_args()

    db = DBManager(Path.cwd())
    user = db.get_user_profile()
    if not user:
        print("Error: User 'Bella' not found in database.")
        return

    uid = user.id

    if args.command == "profile":
        if args.get:
            print(f"Profile: {user.name}, Nickname: {user.nickname}, Grade: {user.current_grade}")
        else:
            db.update_user_profile(user.name, args.nickname, args.grade)
            print(f"Updated profile for {user.name}")

    elif args.command == "uniform":
        if args.get:
            uniforms = db.get_uniforms(uid)
            for u in uniforms: print(f"{u['day']}: {u['type']}")
        elif args.type:
            db.set_uniform(uid, args.day, args.type)
            print(f"Uniform for {args.day} set to {args.type}")

    elif args.command == "schedule":
        if args.get:
            sched = db.get_schedule(uid)
            for s in sched: print(f"{s['day']} {s['start']}: {s['subject']}")
        elif args.day and args.start and args.subject:
            db.add_schedule_entry(uid, args.day, args.start, args.subject)
            print(f"Added {args.subject} to {args.day} at {args.start}")

    elif args.command == "event":
        if args.get:
            events = db.get_events(uid)
            for e in events: print(f"{e['date']} - {e['description']} ({e['status']})")
        elif args.date and args.desc:
            db.add_event(uid, args.date, args.desc, args.reminder)
            print(f"Event added: {args.desc} on {args.date}")

    elif args.command == "memory":
        if args.search:
            mems = db.search_core_memories(args.search)
            for m in mems: print(f"[{m['topic']}] {m['content']}")
        elif args.topic and args.content:
            db.add_core_memory(args.topic, args.content, args.type)
            print(f"Memory added to topic {args.topic}")

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
