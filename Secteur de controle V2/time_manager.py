from PyQt5.QtCore import QObject, QTimer, pyqtSignal


class TimeManager(QObject):
    """Gestionnaire de temps pour la simulation (lecture, pause, avance/retour arrière, vitesse)."""

    time_changed = pyqtSignal(int)
    time_increment_changed = pyqtSignal(int)

    def __init__(self, simulation, interval_ms=50):
        super().__init__()
        self.simulation = simulation
        self.time_increment = 1  # > 0 : avant, < 0 : arrière
        self._last_non_zero_increment = 1

        self.timer = QTimer(self)
        self.timer.setInterval(interval_ms)
        self.timer.timeout.connect(self._on_timeout)

    def _on_timeout(self):
        if self.time_increment != 0:
            self.simulation.increment_time(self.time_increment)
            self.time_changed.emit(self.simulation.time)

    def play(self):
        if self.time_increment == 0:
            self.time_increment = self._last_non_zero_increment or 1
            self.time_increment_changed.emit(self.time_increment)
        if not self.timer.isActive():
            self.timer.start()

    def pause(self):
        if self.timer.isActive():
            self.timer.stop()

    def play_pause(self):
        if self.timer.isActive():
            self.pause()
        else:
            self.play()

    def set_time_increment(self, dt: int):
        self.time_increment = int(dt)
        if self.time_increment != 0:
            self._last_non_zero_increment = self.time_increment
        self.time_increment_changed.emit(self.time_increment)

    def set_time(self, t: int):
        self.simulation.set_time(int(t))
        self.time_changed.emit(self.simulation.time)

    def send_initialization_signals(self):
        self.time_changed.emit(self.simulation.time)
        self.time_increment_changed.emit(self.time_increment)