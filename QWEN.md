# QWEN.md - Project Context

## Project Overview

**Project Name:** Personal AI Employee Hackathon 0 - Bronze Tier

**Purpose:** This project is a hackathon submission for building a "Digital FTE" (Full-Time Equivalent) - an autonomous AI agent that manages personal and business affairs 24/7. The project implements a local-first, agent-driven automation system using **Claude Code** as the reasoning engine and **Obsidian** as the knowledge management dashboard.

**Architecture:** The system follows a Perception → Reasoning → Action pattern:
- **Perception (Watchers):** Python scripts monitor Gmail, WhatsApp, and filesystems to trigger AI actions
- **Reasoning (Claude Code):** AI processes tasks, creates plans, and makes decisions
- **Action (MCP Servers):** Model Context Protocol servers handle external actions (browser automation, email, payments)

**Key Features:**
- Ralph Wiggum persistence loop for multi-step autonomous task completion
- Human-in-the-loop approval workflow for sensitive actions
- Browser automation via Playwright MCP for web interactions
- Obsidian vault as GUI and long-term memory

## Directory Structure

```
AI-Employee-Hackathon-0-BronzeTier-QwenCode/
├── .qwen/skills/
│   └── browsing-with-playwright/    # Browser automation skill
│       ├── SKILL.md                 # Skill documentation
│       ├── references/
│       │   └── playwright-tools.md  # Complete MCP tool reference
│       └── scripts/
│           ├── mcp-client.py        # Universal MCP client (HTTP/stdio)
│           ├── start-server.sh      # Start Playwright MCP server
│           ├── stop-server.sh       # Stop Playwright MCP server
│           └── verify.py            # Server health check
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Main documentation
├── skills-lock.json                 # Skill dependencies
└── QWEN.md                          # This file
```

## Key Files

| File | Purpose |
|------|---------|
| `Personal AI Employee Hackathon 0_...md` | Comprehensive hackathon blueprint with architecture, tiered deliverables (Bronze/Silver/Gold/Platinum), watcher patterns, and CEO briefing templates |
| `.qwen/skills/browsing-with-playwright/SKILL.md` | Browser automation skill documentation with server lifecycle, quick reference, and troubleshooting |
| `.qwen/skills/browsing-with-playwright/scripts/mcp-client.py` | Universal MCP client supporting HTTP and stdio transports |
| `.qwen/skills/browsing-with-playwright/references/playwright-tools.md` | Complete reference for 22 Playwright MCP tools |

## Building and Running

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Claude Code | Active subscription | Primary reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base & dashboard |
| Python | 3.13+ | Watcher scripts & orchestration |
| Node.js | v24+ LTS | MCP servers |

### Playwright MCP Server

```bash
# Start the browser automation server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Verify server is running
python .qwen/skills/browsing-with-playwright/scripts/verify.py

# Stop the server (closes browser)
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh
```

### MCP Client Usage

```bash
# List available tools
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py list -u http://localhost:8808

# Call a tool (navigate to URL)
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://example.com"}'

# Take a screenshot
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_take_screenshot \
  -p '{"type": "png", "fullPage": true}'

# Emit tool schemas as markdown
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py emit \
  -u http://localhost:8808
```

### Common Playwright Operations

```bash
# Get page snapshot (accessibility tree with element refs)
python scripts/mcp-client.py call -u http://localhost:8808 -t browser_snapshot -p '{}'

# Click element
python scripts/mcp-client.py call -u http://localhost:8808 -t browser_click \
  -p '{"element": "Submit button", "ref": "e42"}'

# Type text
python scripts/mcp-client.py call -u http://localhost:8808 -t browser_type \
  -p '{"element": "Search input", "ref": "e15", "text": "hello", "submit": true}'

# Wait for text
python scripts/mcp-client.py call -u http://localhost:8808 -t browser_wait_for \
  -p '{"text": "Success"}'
```

## Development Conventions

### Skill Architecture
- Each skill is self-contained in `.qwen/skills/<skill-name>/`
- `SKILL.md` provides usage documentation
- `scripts/` contains helper scripts and MCP client
- `references/` caches tool schemas for fast access

### MCP Client Pattern
- Use `mcp-client.py` for all MCP server interactions
- Server runs on `http://localhost:8808` with `--shared-browser-context` flag
- Always call `browser_snapshot` before interacting with elements to get current refs
- Stop server when browser work is complete to free resources

### Human-in-the-Loop Pattern
For sensitive actions (payments, sending emails):
1. Claude writes approval request to `/Pending_Approval/`
2. User moves file to `/Approved/` or `/Rejected/`
3. Orchestrator triggers actual MCP action on approval

### Ralph Wiggum Persistence Loop
For autonomous multi-step tasks:
- Stop hook intercepts Claude's exit attempt
- Re-injects prompt if task file not in `/Done/`
- Continues until completion or max iterations

## Hackathon Tiers

| Tier | Requirements | Estimated Time |
|------|--------------|----------------|
| **Bronze** | Obsidian vault, 1 watcher, Claude reading/writing, basic folder structure | 8-12 hours |
| **Silver** | 2+ watchers, LinkedIn posting, Plan.md generation, 1 MCP server, HITL workflow | 20-30 hours |
| **Gold** | Full integration, Odoo accounting, social media integration, weekly audit, Ralph loop | 40+ hours |
| **Platinum** | Cloud deployment, work-zone specialization, vault sync, 24/7 operation | 60+ hours |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Server not responding | `bash scripts/stop-server.sh && bash scripts/start-server.sh` |
| Element not found | Run `browser_snapshot` first to get current refs |
| Click fails | Try `browser_hover` first, then click |
| Form not submitting | Use `"submit": true` with `browser_type` |
| Verification fails | Check process: `pgrep -f "@playwright/mcp"` |

## Resources

- [Main Hackathon Documentation](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Playwright Skill Documentation](./.qwen/skills/browsing-with-playwright/SKILL.md)
- [Playwright Tools Reference](./.qwen/skills/browsing-with-playwright/references/playwright-tools.md)
- [Ralph Wiggum Pattern](https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum)
