# Agent instructions

This repo is used to build a **Paperboy** game with Unreal Engine and VibeUE. Agents should use the following when working on Unreal content.

## VibeUE MCP instructions

**Full instructions for the VibeUE MCP tool** (skills, discovery tools, workflow, and API usage) are in:

- **`.cursor/rules/vibeue.mdc`**

Use that file for:

- Which MCP tools exist (e.g. `manage_skills`, `execute_python_code`, `discover_python_module`, etc.)
- Loading domain skills before Unreal work (e.g. `blueprints`, `umg-widgets`, `materials`)
- The rule to **always** use MCP for Unreal operations and **never** read or write `.uasset` files from disk

The VibeUE MCP server must be running (Unreal Editor open with the Paperboy project and VibeUE enabled). MCP is configured in **`.cursor/mcp.json`**; the server URL must match the protocol (http/https) shown in VibeUE settings.

**API key:** For the agent to run VibeUE tools (e.g. create Blueprints, search assets), a valid API key is required. Add it to **`.cursor/mcp.json`** by appending two args to the VibeUE server's `args` array: `"--header"` and `"Authorization:Bearer YOUR_VIBEUE_API_KEY"`. Get a key at [vibeue.com](https://vibeue.com). Do not commit a real key to the repo; use a placeholder or env reference if the config is shared.

## Guidelines
- For UE5 player input, use Enhanced Input (Input Actions and Mapping Contexts). Do not use legacy axis/action mappings unless the project already relies on them