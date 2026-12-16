# Student Helpdesk Queue

An AI-generated portfolio demo that lets a campus helpdesk sort fictional issues by urgency and trace how each ticket progressed. Runs offline and stores its queue in a local SQLite file.

## Windows quick start

From the project folder in PowerShell, run these against a fresh demo database. Requires Python 3.9+; no third-party packages.

```powershell
py queue_cli.py --db example.sqlite3 add "Demo projector flickers" --priority low
py queue_cli.py --db example.sqlite3 add "Demo portal unavailable" --priority urgent
py queue_cli.py --db example.sqlite3 list
py queue_cli.py --db example.sqlite3 advance 2
py queue_cli.py --db example.sqlite3 advance 2
py queue_cli.py --db example.sqlite3 history 2
py -m unittest -v
```

The first list gives:

```text
#2 [urgent] open: Demo portal unavailable
#1 [low] open: Demo projector flickers
```

The history prints UTC timestamps with `open`, `in_progress`, and `resolved` in order. Resolved tickets stay in history and leave the active list.

## Design and limits

The ticket table holds current status; an event table records each change. Both are updated together in one transaction. Priority ties go to the earlier ticket. This is a local demo, not a real campus service: no accounts, access control, encryption, attachments, or communications. Do not enter real student information.
