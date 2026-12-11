# Animation Keyframe Cel Actions

Krita actions for duplicating, cloning, creating, deleting, and moving animation cels, plus settings for clip-end behavior. Works with Krita 5 and Krita 6.

## Install

1. Download `animation_keyframe_cel_actions.zip`.
2. In Krita, go to **Tools > Scripts > Import Python Plugin from File...** and pick the zip.
3. Restart Krita, then enable **Animation Keyframe Cel Actions** in **Settings > Configure Krita > Python Plugin Manager** if needed.

Find all actions under **Tools > Scripts** (no default shortcuts). Assign shortcuts in **Settings > Configure Krita > Keyboard Shortcuts**.

## Actions

Move the playhead to the frame you want to edit before running an action.

- **Duplicate Cel**: Places a copy on the next frame and moves the playhead there (shifting later cels right if the next frame is occupied). On a held frame, turns the held frame into its own cel without moving the playhead.
- **Duplicate Linked Cel**: Same as **Duplicate Cel**, but the copy stays linked to the source drawing.
- **New Empty Cel**: On a cel, inserts a blank keyframe after it and moves the playhead onto the new cel. On a held frame, makes a blank cel at the current frame. Extends the clip by one when inserting at the clip end.
- **New Hold Cel**: Inserts a hold frame after the current cel and moves the playhead onto it, extending the clip by one at the clip end.
- **Delete Cel**: Removes the cel so the earlier cel holds through it (or pulls later cels left at the start of the clip). On a held frame, removes that frame and pulls later cels left—or shortens the clip by one frame on the last frame. Does nothing before the first cel.
- **Move Cel Forward / Move Cel Backward**: Moves the cel one frame in that direction (swapping if another cel is there) and keeps the moved cel active. Stops at clip edges and requires a keyframe on the current frame.
- **Cel Action Settings**: Opens the settings dialog.

## Settings

Found under **Tools > Scripts > Cel Action Settings** (saved to `<AppDataLocation>/animation_keyframe_cel_actions/config.json`):

- **Clip End: -1** (on by default): Shortens the clip by one frame when **Delete Cel** removes a hold on the last frame, or when **Move Cel Backward** leaves the last frame empty. When off, the clip length stays unchanged (deleting a hold on the last frame does nothing).
- **Loop to start at copy/duplicate** (off by default): Lets **Duplicate Cel** on the last frame wrap to the clip's first frame and overwrite what is there instead of extending the clip.

## Notes

- Works on paint layers; select a single cel on one layer for predictable results, and avoid selecting multiple layers when moving cels.
- Duplicating or cloning replaces whatever is currently on your system clipboard.
- Deleting a linked clone removes only that frame; other linked frames keep their drawing.
- Edits support `Ctrl+Z` undo, including clip-length changes when shortening or extending the clip.
