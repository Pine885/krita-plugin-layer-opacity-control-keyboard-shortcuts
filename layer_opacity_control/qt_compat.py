try:
    from PyQt5.QtWidgets import (
        QCheckBox,
        QDialog,
        QDialogButtonBox,
        QFormLayout,
        QMessageBox,
        QSpinBox,
    )
    from PyQt5.QtGui import QIcon
    from PyQt5.QtCore import QStandardPaths

    QT_BINDING = "PyQt5"
except ImportError:
    from PyQt6.QtWidgets import (
        QCheckBox,
        QDialog,
        QDialogButtonBox,
        QFormLayout,
        QMessageBox,
        QSpinBox,
    )
    from PyQt6.QtGui import QIcon
    from PyQt6.QtCore import QStandardPaths

    QT_BINDING = "PyQt6"

__all__ = [
    "QCheckBox",
    "QDialog",
    "QDialogButtonBox",
    "QFormLayout",
    "QMessageBox",
    "QSpinBox",
    "QIcon",
    "QStandardPaths",
    "QT_BINDING",
]
