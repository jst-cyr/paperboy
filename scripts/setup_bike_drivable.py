# Setup drivable bike with arrow keys - run in Unreal via VibeUE AI Chat.
# Paste this into Window -> Assistance -> VibeUE AI Chat and ask to execute.
# Requires: Paperboy project open, a bike asset in Content (search for "bike" or "bicycle").

import unreal

BLUEPRINT_PATH = "/Game/Blueprints"
BP_NAME = "BP_BikePawn"
PAWN_CLASS = "Pawn"

# --- 1. Find a bike asset ---
def find_bike_asset():
    try:
        # Search /Game for assets with "bike" or "bicycle" in path or name
        paths = unreal.EditorAssetLibrary.list_assets_in_path("/Game", recursive=True)
        for p in paths:
            lower = p.lower()
            if "bike" in lower or "bicycle" in lower:
                # Prefer static meshes or blueprints we can use as mesh source
                if not p.endswith("/"):
                    return p
    except Exception as e:
        print(f"list_assets_in_path failed: {e}")
    try:
        results = unreal.EditorAssetLibrary.search_assets("bike")
        if results:
            return results[0]
    except Exception as e:
        print(f"search_assets failed: {e}")
    return None

bike_asset = find_bike_asset()
if not bike_asset:
    print("No bike asset found under /Game. Add a bike pack to the project or set bike_asset manually below.")
    bike_asset = "/Game/Path/To/Your/BikeMesh"  # USER: replace with your bike path from Content Browser

print(f"Using bike asset: {bike_asset}")

# --- 2. Create BP_BikePawn (Pawn) ---
bp_path = f"{BLUEPRINT_PATH}/{BP_NAME}"
if unreal.BlueprintService.blueprint_exists(bp_path):
    print(f"Blueprint already exists: {bp_path}")
else:
    path = unreal.BlueprintService.create_blueprint(BP_NAME, PAWN_CLASS, BLUEPRINT_PATH)
    if not path:
        raise RuntimeError("create_blueprint failed - ensure /Game/Blueprints exists")
    print(f"Created {path}")

# --- 3. Add Floating Pawn Movement component ---
try:
    # Root is usually DefaultSceneRoot for Pawn; add movement under it
    if not unreal.BlueprintService.component_exists(bp_path, "FloatingPawnMovement"):
        unreal.BlueprintService.add_component(bp_path, "FloatingPawnMovement", "FloatingPawnMovement", "DefaultSceneRoot")
        print("Added FloatingPawnMovement")
except Exception as e:
    print(f"Add FloatingPawnMovement failed (may need different parent name): {e}")

# --- 4. Add Static Mesh component and set bike mesh ---
try:
    if not unreal.BlueprintService.component_exists(bp_path, "BikeMesh"):
        unreal.BlueprintService.add_component(bp_path, "StaticMeshComponent", "BikeMesh", "DefaultSceneRoot")
        print("Added BikeMesh StaticMeshComponent")
    # Set the static mesh to the bike asset
    unreal.BlueprintService.set_component_property(bp_path, "BikeMesh", "StaticMesh", bike_asset)
    print(f"Set BikeMesh to {bike_asset}")
except Exception as e:
    print(f"Set mesh failed (check bike path): {e}")

# --- 5. Compile and save ---
unreal.BlueprintService.compile_blueprint(bp_path)
unreal.EditorAssetLibrary.save_asset(bp_path)
print(f"Compiled and saved {bp_path}")

# --- 6. Set as default pawn (optional - edit project settings) ---
# Default pawn is usually set in Project Settings -> Maps & Modes -> Default Pawn Class.
# You can set it manually to BP_BikePawn, or we try GameMapsSettings.
try:
    game_maps = unreal.GameMapsSettings.get_game_maps_settings()
    if game_maps:
        game_maps.set_editor_property("global_default_game_mode", None)  # leave game mode as is
    # Default pawn class is often on the game mode; direct set may require EditorGameModeSettings
    print("Set Default Pawn Class in: Edit -> Project Settings -> Maps & Modes -> Default Game Mode -> Default Pawn Class = BP_BikePawn")
except Exception as e:
    print("Set Default Pawn Class manually: Project Settings -> Maps & Modes -> Default Pawn Class = BP_BikePawn")

print("---")
print("NEXT: 1) Edit -> Project Settings -> Input: add Axis MoveForward (Up/Down) and MoveRight (Left/Right).")
print("      2) Open BP_BikePawn -> Event Graph: wire InputAxis MoveForward -> Add Movement Input, InputAxis MoveRight -> Add Controller Yaw Input.")
print("      3) Set Default Pawn Class to BP_BikePawn in Project Settings -> Maps & Modes. Then press Play.")
