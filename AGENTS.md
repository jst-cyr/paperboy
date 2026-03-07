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
