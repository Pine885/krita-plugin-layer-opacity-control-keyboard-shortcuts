# Layer Opacity Control v2.2.0

Adjust layer opacity by a configurable percentage via keyboard shortcuts in Krita 5.x and 6.x.

## Install

1. **Tools > Scripts > Import Python Plugin from File...** and select `layer_opacity_control.zip`.
2. Restart Krita.
3. **Settings > Configure Krita > Python Plugin Manager** — enable **Layer Opacity Control**.
4. Restart Krita.
5. **Settings > Configure Krita > Keyboard Shortcuts** — search `Layer Opacity Control` and assign shortcuts.

## Actions

| Action | Description |
|---|---|
| **Increase Layer Opacity** | Raises opacity by the configured percent (clamped to `100%`). |
| **Decrease Layer Opacity** | Lowers opacity by the configured percent (clamped to `0%`). |
| **Configure Opacity Increment** | Opens a dialog to set the step size and multi-layer behavior. |

## Behavior & Settings

- **Percent snapping:** Current opacity is rounded to the nearest whole percent before applying the step delta.
- **Multi-layer support:** Applies to the active layer by default, or all selected layers when **Apply to all selected layers** is enabled.
- **Locked layers:** Skipped automatically; shows a floating message if no unlocked layers change.
- **Config file:** Stored at `<AppDataLocation>/layer_opacity_control/config.json`.

| Setting | Type | Range | Default | Notes |
|---|---|---|---|---|
| `increment_percent` | int | `1..100` | `5` | Legacy `increment` (`1..255`) converts on first read |
| `all_selected_layers` | bool | `true` / `false` | `false` | Obsolete hold-jump keys are removed on save |

## Troubleshooting

| Issue | Fix |
|---|---|
| Actions don't appear | Enable the plugin in Python Plugin Manager and restart Krita. |
| Shortcut has no effect | Restart Krita so the `.action` file finishes installing. |
| Layer won't change | Unlock the layer, or check group pass-through/blend settings on group layers. |
| No active layer / error | Select a layer in an open document; watch for the on-canvas floating notice. |
