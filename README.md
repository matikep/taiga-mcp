# taiga-mcp

🇬🇧 **English** | [🇪🇸 Español](README.es.md)

An [MCP](https://modelcontextprotocol.io) server for [Taiga](https://taiga.io). It lets Claude (or any other MCP client) read and manage projects and user stories on Taiga cloud or a self-hosted instance.

## Tools

| Tool | What it does |
|---|---|
| `list_projects` | Projects you are a member of |
| `project_info` | Kanban statuses and members (user id, name, email) |
| `list_userstories` | A project's user stories, filterable by status, assignee or tags |
| `get_userstory` | Details of a story by its `#ref` number |
| `create_userstory` | Creates a story (subject, description, status, assignee, tags) |
| `update_userstory` | Changes status, assignee, subject, description, tags or due date; adds comments |
| `taiga_get` | Read-only (GET) access to the rest of the API: tasks, issues, epics… |

## Requirements

[uv](https://docs.astral.sh/uv/) (`brew install uv`, or see its website). uv installs Python and the dependencies on its own.

## Configuration

| Variable | Required | Description |
|---|---|---|
| `TAIGA_URL` | yes | Your Taiga URL. For Taiga cloud: `https://api.taiga.io`. `/api/v1` is appended if missing. |
| `TAIGA_USER` + `TAIGA_PASS` | one of the two | Taiga username (or email) and password |
| `TAIGA_TOKEN` | one of the two | Auth token, for accounts that sign in with GitHub or another provider and have no password |
| `TAIGA_INSECURE` | no | `1` to skip TLS certificate verification (servers with self-signed certificates). Use only on a network you trust. |

## Install in Claude Code

```bash
claude mcp add taiga --scope user \
  -e TAIGA_URL=https://taiga.example.org \
  -e TAIGA_USER=your_user \
  -e TAIGA_PASS=your_password \
  -- uvx --from git+https://github.com/matikep/taiga-mcp taiga-mcp
```

## Install in Claude Desktop

In `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "taiga": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/matikep/taiga-mcp", "taiga-mcp"],
      "env": {
        "TAIGA_URL": "https://taiga.example.org",
        "TAIGA_USER": "your_user",
        "TAIGA_PASS": "your_password"
      }
    }
  }
}
```

> Credentials are stored in plain text in the client's configuration. If you can, use an account with only the permissions it needs.

## Example prompts

- "List the cards in *my-project* assigned to Ana"
- "Create a story 'Check fire extinguishers' tagged Inspection and assign it to Pedro"
- "Move #12 to In progress and comment that the materials were ordered"

## Development

```bash
uv run --with pytest pytest     # offline tests
uv run taiga-mcp                # start the server over stdio
```

## License

MIT
