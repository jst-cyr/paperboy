[![MseeP.ai Security Assessment Badge](https://mseep.net/pr/jst-cyr-paperboy-badge.png)](https://mseep.ai/app/jst-cyr-paperboy)

# paperboy
An attempt to learn how to build a game with Unreal Engine and VibeUE.

## Requirements to check

Before building, verify your environment has:

| Requirement | Purpose |
|-------------|---------|
| **Windows 10/11 64-bit** | Unreal Engine target platform |
| **Visual Studio 2022** (with C++ Build Tools) | Unreal C++ compilation; use MSVC v143 toolset |
| **Windows 10/11 SDK** | Required by Unreal build |
| **.NET Framework 4.x** | UnrealBuildTool |
| **Unreal Engine 5.7+** | Project and VibeUE plugin |
| **Git** | Version control; needed for VibeUE GitHub install (optional if using FAB) |
| **Cursor** | IDE for agent-driven workflow with VibeUE MCP |
| **Adequate disk space** | For engine, project, and builds |

Optional: **dotnet CLI** in PATH only if you use .NET SDK for other tools.

You can generate a local `requirements-report.md` (ignored by git) to verify these on your machine.
