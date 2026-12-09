from krita import Extension, Krita
import filecmp
import json
import os
import shutil
import tempfile

from .qt_compat import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QMessageBox,
    QSpinBox,
    QIcon,
    QStandardPaths,
)
from .opacity_math import (
    compute_new_opacity,
    legacy_units_to_percent,
)

try:
    from . import timing
except ImportError:
    class _DisabledTimer:
        def __init__(self, action):
            pass

        def now(self):
            return 0.0

        def mark(self, name, started):
            pass

        def note(self, name, value):
            pass

        def finish(self):
            pass

    class _DisabledTiming:
        Timer = _DisabledTimer

        @staticmethod
        def enabled():
            return False

    timing = _DisabledTiming()

PLUGIN_VERSION = "2.5.0"


class OptionsDialog(QDialog):

    def __init__(self, parent, increment, apply_all_layers):
        super().__init__(parent)
        self.setWindowTitle("Layer Opacity Control")

        layout = QFormLayout(self)

        self.increment_spin = QSpinBox(self)
        self.increment_spin.setRange(1, 100)
        self.increment_spin.setValue(increment)
        self.increment_spin.setSuffix(" %")
        layout.addRow("Opacity increment:", self.increment_spin)

        self.apply_all_check = QCheckBox("Apply to all selected layers", self)
        self.apply_all_check.setChecked(apply_all_layers)
        layout.addRow("", self.apply_all_check)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel,
            self,
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def values(self):
        return (
            self.increment_spin.value(),
            self.apply_all_check.isChecked(),
        )


class LayerOpacityExtension(Extension):

    def __init__(self, parent):
        super().__init__(parent)
        self.plugin_dir = os.path.dirname(__file__)
        self.action_file_name = "layer_opacity_control.action"
        self.default_increment_percent = 5
        self.default_apply_all_layers = False
        self.config_file = self._get_config_file()
        self._config = None

    def _get_config_file(self):
        try:
            data_location = QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppDataLocation
            )
            if data_location:
                config_dir = os.path.join(data_location, "layer_opacity_control")
                os.makedirs(config_dir, exist_ok=True)
                return os.path.join(config_dir, "config.json")
        except Exception:
            pass
        return os.path.join(self.plugin_dir, "config.json")

    def setup(self):
        self.install_action_file()

    def createActions(self, window):
        self.action_increase = window.createAction(
            "layer_opacity_increase",
            "Increase Layer Opacity",
            "tools/scripts"
        )
        self.action_increase.triggered.connect(self.increase_opacity)

        self.action_decrease = window.createAction(
            "layer_opacity_decrease",
            "Decrease Layer Opacity",
            "tools/scripts"
        )
        self.action_decrease.triggered.connect(self.decrease_opacity)

        self.action_configure = window.createAction(
            "layer_opacity_configure",
            "Configure Opacity Increment",
            "tools/scripts"
        )
        self.action_configure.triggered.connect(self.configure_opacity)

    def install_action_file(self):
        try:
            data_location = QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppDataLocation
            )
            if not data_location:
                return

            actions_dir = os.path.join(data_location, "actions")
            os.makedirs(actions_dir, exist_ok=True)

            src = os.path.join(self.plugin_dir, self.action_file_name)
            dst = os.path.join(actions_dir, self.action_file_name)

            if not os.path.exists(src):
                return

            if not os.path.exists(dst) or not filecmp.cmp(src, dst, shallow=False):
                shutil.copyfile(src, dst)
        except Exception:
            pass


    def _load_config(self):
        if self._config is not None:
            return self._config

        config = {}
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, "r", encoding="utf-8") as f:
                    config = json.load(f)
                if not isinstance(config, dict):
                    config = {}
        except Exception:
            config = {}

        if "increment_percent" not in config and "increment" in config:
            try:
                config["increment_percent"] = legacy_units_to_percent(config["increment"])
            except Exception:
                pass

        self._config = config
        return config

    def get_increment_percent(self):
        raw = self._load_config().get("increment_percent", self.default_increment_percent)
        try:
            return max(1, min(100, int(raw)))
        except (TypeError, ValueError):
            return self.default_increment_percent

    def get_apply_all_layers(self):
        value = self._load_config().get(
            "all_selected_layers", self.default_apply_all_layers
        )
        return value if isinstance(value, bool) else self.default_apply_all_layers

    def set_options(self, increment_percent, apply_all_layers):
        self._save_config(
            increment_percent=max(1, min(100, int(increment_percent))),
            all_selected_layers=bool(apply_all_layers),
        )

    def _save_config(self, **changes):
        config = dict(self._load_config())
        config.pop("increment", None)
        config.pop("hold_jump_enabled", None)
        config.pop("hold_jump_ms", None)
        config.update(changes)
        try:
            self._write_config(config)
        except Exception as e:
            QMessageBox.critical(
                self._parent_window(),
                "Layer Opacity Control",
                f"Could not save configuration:\n{e}"
            )
            return
        self._config = config

    def _write_config(self, data):
        config_dir = os.path.dirname(self.config_file) or "."
        os.makedirs(config_dir, exist_ok=True)
        fd, tmp_path = tempfile.mkstemp(prefix=".config-", suffix=".json", dir=config_dir)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            os.replace(tmp_path, self.config_file)
        except Exception:
            try:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except OSError:
                pass
            raise


    def _parent_window(self):
        try:
            return Krita.instance().activeWindow().qwindow()
        except Exception:
            return None

    def _active_view(self, timer=None):
        try:
            started = timer.now() if timer is not None else 0.0
            window = Krita.instance().activeWindow()
            if timer is not None:
                timer.mark("activeWindow", started)
            started = timer.now() if timer is not None else 0.0
            view = window.activeView() if window else None
            if timer is not None:
                timer.mark("activeView", started)
            return view
        except Exception:
            return None

    def _notify(self, message, timer=None):
        view = self._active_view(timer)
        try:
            if view is not None:
                started = timer.now() if timer is not None else 0.0
                view.showFloatingMessage(message, QIcon(), 2000, 0)
                if timer is not None:
                    timer.mark("notify", started)
                return
        except Exception:
            pass


    def _target_nodes(self, doc, timer=None):
        if self.get_apply_all_layers():
            view = self._active_view(timer)
            if view is not None:
                try:
                    started = timer.now() if timer is not None else 0.0
                    nodes = list(view.selectedNodes())
                    if timer is not None:
                        timer.mark("selectedNodes", started)
                    if nodes:
                        return nodes
                except Exception:
                    pass
        started = timer.now() if timer is not None else 0.0
        node = doc.activeNode()
        if timer is not None:
            timer.mark("activeNode", started)
        return [node] if node else []

    @staticmethod
    def _is_locked(node, timer=None):
        started = timer.now() if timer is not None else 0.0
        try:
            locked = getattr(node, "locked", None)
            return bool(locked()) if callable(locked) else False
        except Exception:
            return False
        finally:
            if timer is not None:
                timer.mark("locked", started)

    @staticmethod
    def _apply_opacity(node, opacity, timer=None):
        started = timer.now() if timer is not None else 0.0
        node.setOpacity(opacity)
        if timer is not None:
            timer.mark("setOpacity", started)

        started = timer.now() if timer is not None else 0.0
        mode = node.blendingMode()
        if timer is not None:
            timer.mark("blendingMode", started)

        started = timer.now() if timer is not None else 0.0
        node.setBlendingMode(mode)
        if timer is not None:
            timer.mark("setBlendingMode", started)

    def _modify_opacity(self, delta):
        timer = timing.Timer("increase" if delta >= 0 else "decrease")
        try:
            self._modify_opacity_impl(delta, timer)
        except Exception:
            self._notify("Layer Opacity Control: error.", timer)
        finally:
            timer.finish()

    def _resolve_nodes(self, timer):
        started = timer.now()
        doc = Krita.instance().activeDocument()
        timer.mark("activeDocument", started)
        if not doc:
            self._notify("Layer Opacity Control: no active document.", timer)
            return None

        nodes = self._target_nodes(doc, timer)
        if not nodes:
            self._notify("Layer Opacity Control: no active layer.", timer)
            return None
        return nodes

    def _apply_to_nodes(self, nodes, target_for, timer=None):
        changed = 0
        locked = 0

        for node in nodes:
            if self._is_locked(node, timer):
                locked += 1
                continue
            try:
                started = timer.now() if timer is not None else 0.0
                current_opacity = node.opacity()
                if timer is not None:
                    timer.mark("opacity", started)
                new_opacity = target_for(current_opacity)
                if new_opacity == current_opacity:
                    continue
                self._apply_opacity(node, new_opacity, timer)
                changed += 1
            except Exception:
                pass

        return changed, locked

    def _report_result(self, changed, locked, timer=None):
        if changed == 0 and locked:
            self._notify("Layer Opacity Control: layer is locked.", timer)
        elif changed > 1:
            self._notify(f"Layer Opacity Control: adjusted {changed} layers.", timer)

    def _modify_opacity_impl(self, delta, timer):
        nodes = self._resolve_nodes(timer)
        if nodes is None:
            return

        timer.note("nodes", len(nodes))
        increment_percent = self.get_increment_percent()
        changed, locked = self._apply_to_nodes(
            nodes,
            lambda current: compute_new_opacity(current, delta, increment_percent),
            timer,
        )
        timer.note("changed", changed)
        timer.note("locked_nodes", locked)
        self._report_result(changed, locked, timer)

    def increase_opacity(self):
        self._modify_opacity(1)

    def decrease_opacity(self):
        self._modify_opacity(-1)

    def configure_opacity(self):
        dialog = OptionsDialog(
            self._parent_window(),
            self.get_increment_percent(),
            self.get_apply_all_layers(),
        )
        if dialog.exec():
            self.set_options(*dialog.values())
