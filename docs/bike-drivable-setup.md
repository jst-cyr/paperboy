# Bike drivable setup (VibeUE runbook)

## Status: DefaultPawn option (no manual steps)

**BP_BikeDefaultPawn** at `/Game/Blueprints/BP_BikeDefaultPawn`: parent **DefaultPawn**, bike mesh (Mini_bicycle) attached, collision sphere hidden. **Default Pawn Class** on GM_Paperboy is set to **BP_BikeDefaultPawn**. Legacy axis mappings (MoveForward, MoveRight) with **WASD and arrow keys** are in DefaultInput.ini. **No manual steps** — press **Play** and move with **WASD or arrow keys**. Movement is DefaultPawn’s built-in (fly-style in view direction). For bike-style “forward + yaw” steering, use the Enhanced Input setup below or a custom Pawn.

---

## Status: Enhanced Input — one manual step

**Done via VibeUE MCP:** Input Actions **IA_MoveForward** and **IA_Turn** (Axis1D) at `/Game/Input/`. Input Mapping Context **IMC_Bike** at `/Game/Input/IMC_Bike` with arrow keys: IA_MoveForward ← Up (1.0), Down (-1.0 via Negate); IA_Turn ← Right (1.0), Left (-1.0 via Negate). In **BP_BikePawn** (`/Game/Blueprints/BP_BikePawn`): Enhanced Input Action nodes for IA_MoveForward and IA_Turn wired to **Add Movement Input** and **Add Controller Yaw Input** (Ongoing → exec, ActionValue → ScaleValue/Val). BeginPlay has **Get Player Controller** (Player Index 0) and an **Add Mapping Context** node; the “Get Enhanced Input Local Player Subsystem” node could not be added programmatically.

**You do this once:** Open **BP_BikePawn** → **Event Graph**. From the **Get Player Controller** node’s **Return Value** pin, drag and add **Get Enhanced Input Local Player Subsystem**. From that node’s return value, drag and add **Add Mapping Context**. On **Add Mapping Context**: set **Mapping Context** = `IMC_Bike` (asset `/Game/Input/IMC_Bike`), **Priority** = `0`. Connect **Event BeginPlay** (then) → **Add Mapping Context** (execute). Compile and Save. Then **Play** — drive with arrow keys. No legacy axis mappings are used; the project has no `Config/DefaultInput.ini` to remove.

---

Use this runbook to make the downloaded bike asset drivable with arrow keys. Run steps **in order**. Use VibeUE MCP in Cursor when available; otherwise use the Unreal Editor Python console fallbacks below.

**Note:** If the agent reported that VibeUE MCP tools were not available in this session, run these steps yourself in Cursor (with Unreal open and VibeUE MCP connected) or use the Python/manual fallbacks in each section.

---

## 1. Find the bike asset path

### Via VibeUE MCP

1. Load the asset-management skill and search:
   ```
   manage_skills(action="load", skill_name="asset-management")
   ```
2. Then either use the skill’s search API or run:
   ```
   execute_python_code
   ```
   With code that searches for "bike" or "bicycle" (see Python fallback below). If the skill exposes a search function, use that first.

### Python fallback (Editor console or `execute_python_code`)

```python
import unreal

# Option A: EditorAssetLibrary list/search
editor_asset_lib = unreal.EditorAssetLibrary()
# List assets in /Game and filter by name
asset_paths = editor_asset_lib.list_assets("/Game", recursive=True, include_folder=False)
bike_paths = [p for p in asset_paths if "bike" in p.lower() or "bicycle" in p.lower()]
for p in bike_paths:
    print(p)

# Option B: Asset registry (faster for large projects)
registry = unreal.AssetRegistryHelpers.get_asset_registry()
filter = unreal.ARFilter(
    class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "StaticMesh")],
    recursive_paths=True
)
filter.include_only_on_disk_assets = False
results = registry.get_assets(filter)
for asset_data in results:
    name = asset_data.asset_name.to_string()
    path = asset_data.object_path.to_string()
    if "bike" in name.lower() or "bicycle" in name.lower():
        print(path)
```

**Note:** Record the bike asset path (e.g. `/Game/Path/To/SM_Bike` or `/Game/Path/To/Bike`) for step 2.

---

## 2. Create BP_BikePawn with bike mesh and movement

### Via VibeUE MCP

1. Load blueprints skill:
   ```
   manage_skills(action="load", skill_name="blueprints")
   ```
2. Create Pawn Blueprint:
   - Use `BlueprintService.create_blueprint("BP_BikePawn", "Pawn", "/Game/Blueprints")`.
3. Add components:
   - Add **Floating Pawn Movement**: `BlueprintService.add_component` with component type for floating pawn movement (check skill’s `vibeue_apis` for exact name, e.g. `FloatingPawnMovement` or `FloatingPawnMovementComponent`).
   - Add **Static Mesh**: add a Static Mesh component and set its **Mesh** property to the bike asset path from step 1.
4. Compile the blueprint (use the skill’s compile API if present).

### Manual fallback

- In Editor: **Content Browser** → right‑click in `/Game/Blueprints` → **Blueprint Class** → choose **Pawn** → name `BP_BikePawn`.
- Open `BP_BikePawn` → **Add** → **Floating Pawn Movement**.
- **Add** → **Static Mesh** → in Details set **Static Mesh** to your bike asset (from step 1).
- **Compile** and **Save**.

---

## 3. Add Enhanced Input (arrow keys)

### Via VibeUE MCP

1. Load project-settings skill if needed:
   ```
   manage_skills(action="load", skill_name="project-settings")
   ```
2. Use `execute_python_code` to add axis mappings. Unreal’s default input is often in **Project Settings → Input** and/or `Config/DefaultInput.ini`. Example mapping intent:
   - **MoveForward**: Up = 1.0, Down = -1.0
   - **MoveRight**: Right = 1.0, Left = -1.0

The project now uses **Enhanced Input** (see Status). Input Actions: **IA_MoveForward**, **IA_Turn** at `/Game/Input/`. **IMC_Bike** at `/Game/Input/IMC_Bike`. No legacy `DefaultInput.ini` in this project.

### Python fallback (legacy only) (Editor or `execute_python_code`)

```python
import unreal

# Get project settings and add axis mappings
# DefaultInput.ini is under Config/; we can modify via LocalOverride or project settings API
project_settings = unreal.ProjectSettings()
if not project_settings:
    print("ProjectSettings not available")
else:
    # Unreal 5 often uses Enhanced Input; for legacy axis bindings we may need to edit DefaultInput.ini
    # This example assumes we're adding to the project's input settings
    pass

# Alternative: edit DefaultInput.ini programmatically
# Path: <ProjectDir>/Config/DefaultInput.ini
# Add under [/Script/Engine.InputSettings] AxisMappings or similar
```

If your project uses **Enhanced Input**, add actions and bindings there instead; the project-settings skill may expose the right API. For **legacy input**, you can add to `Config/DefaultInput.ini`:

```ini
[/Script/Engine.InputSettings]
+AxisMappings=(AxisName="MoveForward",Scale=1.0,Key=Up)
+AxisMappings=(AxisName="MoveForward",Scale=-1.0,Key=Down)
+AxisMappings=(AxisName="MoveRight",Scale=1.0,Key=Right)
+AxisMappings=(AxisName="MoveRight",Scale=-1.0,Key=Left)
```

Then set **Default Pawn Class** (step 5) to `BP_BikePawn` and implement input in the pawn (step 4).

---

## 4. Event Graph: Enhanced Input → movement and yaw

### Via VibeUE MCP

- Use Blueprint skill’s node APIs (e.g. `add_function_call_node`, `connect_nodes`) to:
  - Use **InputAxis MoveForward** and **InputAxis MoveRight** (or your mapping names).
  - Call **Add Movement Input** with the appropriate direction (e.g. forward axis × GetActorForwardVector for MoveForward, right × GetActorRightVector for MoveRight).
  - Call **Add Controller Yaw Input** for turning (e.g. scale MoveRight for left/right).
- If the skill doesn’t support full Event Graph wiring, create the blueprint and components (step 2) and do the wiring manually as below.

### Manual fallback

1. Open **BP_BikePawn** → **Event Graph**.
2. **InputAxis MoveForward** → **Add Movement Input**:
   - Target = self (pawn), World Direction = **Get Actor Forward Vector** × axis value, Scale Value = axis value (or 1.0 and use axis as scale).
3. **InputAxis MoveRight**:
   - **Add Movement Input**: World Direction = **Get Actor Right Vector**, Scale Value = axis value.
   - **Add Controller Yaw Input**: Yaw value = axis value × turn rate (e.g. 2.0).
4. **Compile** and **Save**.

---

## 5. Set default pawn to BP_BikePawn

### Via VibeUE MCP

- Use project-settings skill or `execute_python_code` to set the **Default Pawn Class** (or game mode default pawn) to `BP_BikePawn` (path `/Game/Blueprints/BP_BikePawn.BP_BikePawn` or as returned by the Blueprint API).

### Python fallback

```python
import unreal

# Option: set via World Settings / Game Mode
# Default game mode is often set in Project Settings → Maps & Modes → Default GameMode
# That Game Mode's Default Pawn Class must be set to BP_BikePawn

editor_subsystem = unreal.UnrealEditorSubsystem()
if editor_subsystem:
    # Get current world / editor world
    world = unreal.EditorLevelLibrary.get_editor_world()
    if world:
        game_mode = world.get_authority_game_mode()
        if game_mode:
            game_mode.default_pawn_class = unreal.load_class(None, "/Game/Blueprints/BP_BikePawn.BP_BikePawn_C")
```

### Manual fallback

- **Project Settings** → **Maps & Modes** → **Default GameMode** (e.g. GameModeBase) → **Default Pawn Class** → choose **BP_BikePawn**.
- Or set **Game Mode Override** in **World Settings** for the current level and set its Default Pawn to **BP_BikePawn**.

---

## Summary checklist

| Step | What to do | Result |
|------|------------|--------|
| 1 | Search assets for "bike"/"bicycle" (MCP or Python) | **Bike path** (e.g. `/Game/.../SM_Bike`) |
| 2 | Create `BP_BikePawn` (Pawn), add Floating Pawn Movement + Static Mesh (bike), compile | **BP_BikePawn** at `/Game/Blueprints/` |
| 3 | Enhanced Input: IA_MoveForward, IA_Turn, IMC_Bike at /Game/Input/ (arrow keys) | Arrow keys mapped |
| 4 | In BP_BikePawn Event Graph: IA_MoveForward/IA_Turn (Ongoing, ActionValue) → Add Movement Input / Add Controller Yaw Input; BeginPlay: add Get Enhanced Input Local Player Subsystem + Add Mapping Context (IMC_Bike) | Bike moves and turns |
| 5 | Set Default Pawn Class to BP_BikePawn | Play possesses the bike |

**If API key is rejected:** Ensure `.cursor/mcp.json` has the correct `Authorization:Bearer YOUR_KEY` and that the key is valid at [vibeue.com](https://vibeue.com). Do not commit a real key.

**If a step fails:** Note the error, continue with the next step and use the manual/Python fallbacks where possible.
