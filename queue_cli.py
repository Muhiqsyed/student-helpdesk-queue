"""Offline queue for fictional campus support tickets."""
import argparse
from contextlib import closing
import sqlite3
import sys

STAGES = {"open": "in_progress", "in_progress": "resolved"}
PRIORITIES = ("urgent", "normal", "low")

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="queue.sqlite3")
    cmds = parser.add_subparsers(dest="command", required=True)
    add = cmds.add_parser("add")
    add.add_argument("title")
    add.add_argument("--priority", choices=PRIORITIES, default="normal")
    cmds.add_parser("list")
    for name in ("advance", "history"):
        cmds.add_parser(name).add_argument("ticket", type=int)
    args = parser.parse_args(argv)
    try:
        with closing(sqlite3.connect(args.db)) as db, db:
            db.execute("PRAGMA foreign_keys=ON")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS ticket(
                    id INTEGER PRIMARY KEY, title TEXT NOT NULL,
                    priority INTEGER NOT NULL, status TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS event(
                    id INTEGER PRIMARY KEY,
                    ticket_id INTEGER NOT NULL REFERENCES ticket(id),
                    status TEXT NOT NULL,
                    occurred TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
            """)
            db.execute("BEGIN IMMEDIATE")
            if args.command == "add":
                title = args.title.strip()
                if not 1 <= len(title) <= 100 or not title.isprintable():
                    raise ValueError("Use a printable title of 1 to 100 characters.")
                ticket = db.execute(
                    "INSERT INTO ticket(title,priority,status) VALUES(?,?,?)",
                    (title, PRIORITIES.index(args.priority), "open")).lastrowid
                db.execute("INSERT INTO event(ticket_id,status) VALUES(?,?)", (ticket, "open"))
                print(f"Created #{ticket}: {title}")
            elif args.command == "list":
                for ticket,title,priority,status in db.execute(
                    "SELECT id,title,priority,status FROM ticket WHERE status!='resolved' ORDER BY priority,id"):
                    print(f"#{ticket} [{PRIORITIES[priority]}] {status}: {title}")
            else:
                row = db.execute("SELECT status FROM ticket WHERE id=?", (args.ticket,)).fetchone()
                if row is None:
                    raise ValueError("Ticket not found.")
                if args.command == "history":
                    for status, stamp in db.execute(
                        "SELECT status,occurred FROM event WHERE ticket_id=? ORDER BY id", (args.ticket,)):
                        print(f"{stamp} UTC: {status}")
                else:
                    stage = STAGES.get(row[0])
                    if stage is None:
                        raise ValueError("Ticket is already resolved.")
                    db.execute("UPDATE ticket SET status=? WHERE id=?", (stage, args.ticket))
                    db.execute("INSERT INTO event(ticket_id,status) VALUES(?,?)", (args.ticket,stage))
                    print(f"#{args.ticket}: {stage}")
    except (ValueError, sqlite3.Error) as error:
        print(error, file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
