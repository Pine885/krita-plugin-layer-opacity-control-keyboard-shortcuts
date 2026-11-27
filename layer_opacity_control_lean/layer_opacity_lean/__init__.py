from krita import Extension, Krita

STEP = 5


def step(opacity, delta):
    p = int(opacity * 100 / 255 + 0.5) + delta * STEP
    return int(max(0, min(100, p)) * 255 / 100 + 0.5)

def adjust(node, delta):
    if node.locked():
        return
    current = node.opacity()
    new = step(current, delta)
    if new == current:
        return
    node.setOpacity(new)
    node.setBlendingMode(node.blendingMode())


def run(delta):
    doc = Krita.instance().activeDocument()
    node = doc.activeNode() if doc else None
    if node is None:
        return
    try:
        adjust(node, delta)
    except Exception:
        pass


class LeanExtension(Extension):
    def setup(self):
        pass

    def createActions(self, window):
        for name, text, delta in (
            ("increase", "Increase Layer Opacity (Lean)", 1),
            ("decrease", "Decrease Layer Opacity (Lean)", -1),
        ):
            action = window.createAction(
                "layer_opacity_lean_" + name, text, "tools/scripts"
            )
            action.triggered.connect(lambda _=False, d=delta: run(d))


try:
    Krita.instance().addExtension(LeanExtension(Krita.instance()))
except Exception:
    pass
