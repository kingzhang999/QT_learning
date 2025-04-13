from PyQt6.QtCore import QObject, pyqtSignal


class DownloadManagerSignals(QObject):
    error = pyqtSignal(str)
    result = pyqtSignal(object)