# Layer Opacity Lean

Small Krita plugin: steps active layer opacity by 5 percent. No config file or dialog.

Install: Import Python Plugin from File, restart, enable "Layer Opacity Lean" in the Python Plugin Manager, restart. Actions are under Tools > Scripts. For shortcuts, follow the steps below.

## Enable shortcuts

The plugin installs its actions, but Krita only lists them in Keyboard Shortcuts after its action file is in the Krita actions folder. Do this once:

1. Quit Krita.
2. Find `layer_opacity_lean.action` in the installed plugin folder:
   - Linux: `~/.local/share/krita/pykrita/layer_opacity_lean/`
   - Windows/macOS: `<AppDataLocation>/pykrita/layer_opacity_lean/`
3. Copy it to the actions folder:
   - Linux: `~/.local/share/krita/actions/`
   - Windows/macOS: `<AppDataLocation>/actions/`
4. Start Krita, then open Settings > Configure Krita > Keyboard Shortcuts and search for `Lean`.
5. Assign keys to **Increase Layer Opacity (Lean)** and **Decrease Layer Opacity (Lean)**.

Without this step the actions still appear under Tools > Scripts, but they cannot be assigned shortcuts.

