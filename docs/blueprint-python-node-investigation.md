# Blueprint Node Creation via Python (VibeUE MCP) – Investigation Summary

## Goal

Automate adding **"Get Enhanced Input Local Player Subsystem"** and **"Add Mapping Context"** in `BP_BikePawn` Event Graph via Python (VibeUE MCP).

---

## 1. Blueprints skill and BlueprintService

- **Skill loaded:** `manage_skills(action="load", skill_name="blueprints")`.
- **VibeUE classes:** `BlueprintService`, `AssetDiscoveryService`.
- **Relevant BlueprintService methods:**

| Method | Purpose |
|--------|--------|
| `open_function_graph(blueprint_path, function_name)` | Open blueprint and focus a graph (e.g. `"EventGraph"`) |
| `get_nodes_in_graph(blueprint_path, graph_name)` | List nodes (returns `Array[BlueprintNodeInfo]`) |
| `get_connections(blueprint_path, graph_name)` | List connections |
| `get_node_pins(blueprint_path, graph_name, node_id)` | Get pin info for a node |
| `connect_nodes(bp, graph, src_id, src_pin, tgt_id, tgt_pin)` | Connect two pins |
| `set_node_pin_value(bp, graph, node_id, pin_name, value)` | Set pin default value |
| `create_node_by_key(blueprint_path, graph_name, spawner_key, pos_x, pos_y)` | Create node by spawner key from `discover_nodes` |
| `add_function_call_node(blueprint_path, graph_name, function_owner_class, function_name, pos_x, pos_y)` | Add a CallFunction node by class + function name |
| `discover_nodes(blueprint_path, search_term, category, max_results)` | Get spawner keys for `create_node_by_key` |
| `add_input_action_node(...)` | Add Enhanced Input Action event node (IA_*) |
| `add_event_node`, `add_branch_node`, `add_math_node`, `add_get_variable_node`, `add_set_variable_node`, `add_cast_node`, `add_print_string_node` | Convenience node creators |

---

## 2. Unreal Editor Python API (Blueprint graph editing)

- **`unreal.BlueprintEditorLibrary`** (engine):
  - **Opening / finding graphs:** `find_event_graph(blueprint)`, `find_graph(blueprint, graph_name)`.
  - **Graphs:** `add_function_graph(blueprint, func_name)`, `remove_function_graph`, `rename_graph`, `remove_graph`.
  - **Compile:** `compile_blueprint(blueprint)`.
  - **Variables / types:** `add_member_variable`, `get_basic_type_by_name`, `get_class_reference_type`, `get_object_reference_type`, `get_struct_type`, `get_array_type`, etc.
  - **No API** for: creating a single graph node (e.g. CallFunction), connecting two pins, or setting a pin default value. So **node-level editing is not exposed** in BlueprintEditorLibrary.

- **`unreal.BlueprintService`** (VibeUE) is what provides node/pin operations: `add_function_call_node`, `create_node_by_key`, `connect_nodes`, `set_node_pin_value`, `get_node_pins`, etc.

- Other relevant types: `BlueprintNodeInfo`, `BlueprintPinInfo`, `BlueprintConnectionInfo`, `BlueprintNodeTypeInfo` (spawner_key, display_name, category, etc.).

---

## 3. BlueprintService: node/graph/pin/connect/create methods

- **Node:** `get_nodes_in_graph`, `create_node_by_key`, `add_function_call_node`, `add_*` (add_event_node, add_branch_node, add_math_node, add_get_variable_node, add_set_variable_node, add_cast_node, add_print_string_node, add_input_action_node), `set_node_position` (from skill), `set_node_pin_value`, `get_node_pins`, `split_pin`, `recombine_pin`, `disconnect_pin`.
- **Graph:** `open_function_graph`, `get_nodes_in_graph`, `get_connections`.
- **Pin:** `get_node_pins`, `set_node_pin_value`, `split_pin`, `recombine_pin`, `disconnect_pin`.
- **Connect:** `connect_nodes`, `get_connections`, `disconnect_pin`.
- **Create node:** `create_node_by_key(spawner_key)`, `add_function_call_node(function_owner_class, function_name)`.

**Finding:** There is **no separate “create node by function signature”** method. The two creation paths are:

1. **`create_node_by_key`** – requires a `spawner_key` from `discover_nodes`. Enhanced Input nodes (e.g. “Get Enhanced Input Local Player Subsystem”) do **not** appear in `discover_nodes` (see below), so no key exists for that node.
2. **`add_function_call_node`** – creates a **CallFunction** node given a class and function name. It works for many engine/library functions (e.g. `KismetSystemLibrary::PrintString`) and for **Add Mapping Context** (see below). It does **not** create **GetSubsystem**-style nodes; the “Get Enhanced Input Local Player Subsystem” node is a different K2 node type, and no tested class/function pair (e.g. `GameplayStatics::GetEnhancedInputLocalPlayerSubsystem`, `LocalPlayerSubsystem::GetEnhancedInputLocalPlayerSubsystem`) created that node.

---

## 4. Tests in `/Game/Blueprints/BP_BikePawn` Event Graph

- **Blueprint path used:** `/Game/Blueprints/BP_BikePawn.BP_BikePawn`  
- **Graph:** `EventGraph`.

**Discover_nodes:**

- `discover_nodes(bp_path, "Enhanced Input", max_results=15)` → **0 results**.
- `discover_nodes(bp_path, "Mapping Context", max_results=10)` → **0 results**.
- `discover_nodes(bp_path, "Get Subsystem", max_results=15)` → **0 results**.
- So **no spawner keys** for “Get Enhanced Input Local Player Subsystem” or “Add Mapping Context”;
- **`create_node_by_key` cannot be used** for these Enhanced Input nodes.

**add_function_call_node:**

- `add_function_call_node(bp_path, "EventGraph", "KismetSystemLibrary", "PrintString", 400, 300)` → **Success** (returns node GUID).
- `add_function_call_node(bp_path, "EventGraph", "EnhancedInputLocalPlayerSubsystem", "AddMappingContext", 600, 400)` → **Success** (returns node GUID). The created node has pins: `execute`, `then`, `self`, `MappingContext`, `Priority`, `Options`.
- Tried getter-style calls (e.g. `GameplayStatics`/`GetEnhancedInputLocalPlayerSubsystem`, `LocalPlayerSubsystem`/`GetEnhancedInputLocalPlayerSubsystem`, `LocalPlayer`/`GetSubsystem`) → **all return empty string** (node not created). The “Get Enhanced Input Local Player Subsystem” Blueprint node is a **GetSubsystem** K2 node, not a simple CallFunction, and is not creatable via `add_function_call_node` with the tested names.

**Conclusion of tests:** We can **create and use the “Add Mapping Context” node** from Python. We **cannot create** the “Get Enhanced Input Local Player Subsystem” node with the current APIs.

---

## 5. Summary: Can we automate adding both nodes?

**Partially.**

- **“Add Mapping Context”:**
  - **Yes.** Use `BlueprintService.add_function_call_node(blueprint_path, "EventGraph", "EnhancedInputLocalPlayerSubsystem", "AddMappingContext", x, y)`.
  - Then use `set_node_pin_value` to set **MappingContext** (asset path or object) and **Priority** (integer), and **connect_nodes** to wire execution and to connect the **subsystem object** (return value of “Get Enhanced Input Local Player Subsystem”) to the **self** pin of the Add Mapping Context node.

- **“Get Enhanced Input Local Player Subsystem”:**
  - **No**, with current VibeUE/engine Python APIs:
    - **create_node_by_key:** `discover_nodes` does not return any spawner key for this (or other Enhanced Input subsystem) node, so we cannot create it by key.
    - **add_function_call_node:** Only creates **CallFunction** nodes. The getter is a **GetSubsystem**-style node; no tested class/function pair created it, and there is no other exposed “create node by function name” that targets this node type.

So:

- **Fully automated** “Event BeginPlay → Get Enhanced Input Local Player Subsystem → Add Mapping Context” **cannot** be done today, because the **getter node cannot be created** from Python.
- **Semi-automated** flow is possible: create the “Add Mapping Context” node, set its pin values, and connect it to an existing “Get Enhanced Input Local Player Subsystem” node if that node is added manually (or already exists).

**What’s missing for full automation:** A way to create the “Get Enhanced Input Local Player Subsystem” node from Python, either:

- by **spawner key** (VibeUE would need to expose Enhanced Input GetSubsystem nodes in `discover_nodes` and support them in `create_node_by_key`), or  
- by a dedicated **“add get subsystem node”** (or similar) API that can create GetSubsystem nodes by subsystem class (e.g. `EnhancedInputLocalPlayerSubsystem`).

---

## References

- Blueprints skill: `manage_skills(action="load", skill_name="blueprints")`; workflows and gotchas in skill content.
- VibeUE rules: `.cursor/rules/vibeue.mdc`.
- Enhanced Input setup: `docs/bike-drivable-setup.md` (and existing agent transcripts on Enhanced Input + BP_BikePawn).
