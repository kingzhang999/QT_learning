from PyQt6.QtCore import QObject, pyqtSignal


class ToolBoxSignals(QObject):
    progress_update = pyqtSignal(str)
    finished = pyqtSignal(str)