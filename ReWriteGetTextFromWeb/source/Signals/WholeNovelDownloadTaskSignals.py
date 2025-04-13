from PyQt6.QtCore import QObject, pyqtSignal


class WholeNovelDownloadTaskSignals(QObject):
    error = pyqtSignal(str)
    progress_update = pyqtSignal(str)
    result = pyqtSignal(str)