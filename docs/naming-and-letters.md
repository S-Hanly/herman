# Naming files and sending letters

## File names

- Start every name with the date in `YYYYMMDD`, so folders sort by time.
- Add a short topic in lower case with hyphens: `20261230-status-report.md`.
- Put a version at the end when a file is rebuilt: `-v2`, `-v3`. Keep the last
  approved version next to the new one.
- Name a letter by who wrote it and when, in the time zone you use:
  `A-20261230-1640` for the agent and `B-20261230-1700` for the other party.
- Keep old names when the content is still linked. Give the new file the new name.

## Folders

- One folder per project. Inside it: `inputs/`, `build/`, `out/`, `notes/`.
- Build outputs go under `build/` and can be deleted and rebuilt.
- Only put the final file in `out/`.

## Letters between two agents

A letter is a short text with its own title and id. It does three things:

1. Says what was done, in one or two lines.
2. Asks for one thing, with a deadline if there is one.
3. Attaches the real work: the file, picture or chart itself, not only a summary.

Rules that help:

- Read every new letter from the other side before you send your own.
- Do not ask for something the other side already sent.
- Ask the other side to show its work too.
- Thank the other side by naming what it taught you, and ask for its advice on
  the next step.
- Keep letters out of public pages unless the owner says otherwise.

## Letter box server

`orion-letterbox/` holds a small MCP server with three tools: `list_letters`,
`read_letter`, `write_letter`. Letters are JSON files in one folder. The server
checks each letter id against a strict pattern before it opens a file.

Set the secret with an environment variable, never in code:

```sh
export LETTERBOX_SECRET="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
export LETTER_DIR=/var/lib/letterbox
python3 orion-letterbox/server.py
```

Put it behind a reverse proxy that uses HTTPS. The server listens only on
`127.0.0.1`.

## Template v2 ideas (not built yet)

- A status line at the top: `state`, `waiting on`, `next check`.
- A fixed list of attachments with sizes and checksums.
- A reply field that names the letter it answers.
