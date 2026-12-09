import sys
from PyQt5.QtCore import QPointF, Qt
from PyQt5.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF
from PyQt5.QtWidgets import (
    QApplication,
    QGraphicsPolygonItem,
    QGraphicsScene,
    QGraphicsView,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

import Geometrie
from Traffic_2 import Flight
from Visualisation_traffic import Visualisation
import Balise_2 as Balise
from time_manager import TimeManager

# Constantes du Widget.
LARGEUR = 800
HAUTEUR = 450
AIRPORT_Z_VALUE = 0

# Définition des points du secteur de controle.
pt_a = Geometrie.Point(210, 85, 0)
pt_b = Geometrie.Point(390, 60, 0)
pt_c = Geometrie.Point(565, 95, 0)
pt_d = Geometrie.Point(630, 185, 0)
pt_e = Geometrie.Point(595, 295, 0)
pt_f = Geometrie.Point(475, 365, 0)
pt_g = Geometrie.Point(340, 380, 0)
pt_h = Geometrie.Point(235, 325, 0)
pt_i = Geometrie.Point(170, 230, 0)
pt_j = Geometrie.Point(180, 145, 0)

# Liste des points du secteur.
pt_secteur = [pt_a, pt_b, pt_c, pt_d, pt_e, pt_f, pt_g, pt_h, pt_i, pt_j]

# Couleur du secteur et arrière-plan.
background_clr = "#111111"
secteur_clr = "#222222"


class SimulationLocale:
    """Structure minimale compatible avec TimeManager avant branchement du moteur complet."""

    def __init__(self, time=0):
        self.time = time

    def set_time(self, t: int):
        self.time = t

    def increment_time(self, dt: int):
        self.time += dt


class BaliseGraphicsItem(QGraphicsPolygonItem):
    def __init__(self, balise_obj: Balise):
        super().__init__()
        self.balise_obj = balise_obj
        self.setPos(balise_obj.point.x, balise_obj.point.y)
        self.setZValue(5)

    def paint(self, painter: QPainter, option, widget=None):
        painter.save()
        painter.translate(-self.balise_obj.point.x, -self.balise_obj.point.y)
        self.balise_obj.draw_balise(painter)
        painter.restore()


class VueGraphique(QGraphicsView):
    def __init__(self, scene: QGraphicsScene):
        super().__init__(scene)
        self.setRenderHint(QPainter.Antialiasing)
        self.setBackgroundBrush(QBrush(QColor(background_clr)))
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)

    def zoom_view(self, facteur: float):
        self.scale(facteur, facteur)

    def wheelEvent(self, event):
        facteur = 1.15 if event.angleDelta().y() > 0 else 1 / 1.15
        self.zoom_view(facteur)


class FenetreSecteur(QWidget):
    def __init__(self, pt_secteur: list[Geometrie.Point], list_balise, list_avion=None, simulation=None):
        super().__init__()
        self.setWindowTitle("Secteur de controle - ZONE 1")
        self.resize(LARGEUR, HAUTEUR + 50)

        self.simulation = simulation if simulation is not None else SimulationLocale()
        self.time_manager = TimeManager(self.simulation)

        self.points = [QPointF(pt.x, pt.y) for pt in pt_secteur]
        self.polygone_secteur = QPolygonF(self.points)

        self.z_min = 29000
        self.z_max = 41000

        self.scene = QGraphicsScene(0, 0, LARGEUR, HAUTEUR, self)
        self.view = VueGraphique(self.scene)

        # 1. Polygone du secteur dans la scène
        pen_polygone = QPen(QColor("#195577"), 3, Qt.SolidLine)
        brush_polygone = QBrush(QColor(secteur_clr), Qt.SolidPattern)
        item_secteur = self.scene.addPolygon(self.polygone_secteur, pen_polygone, brush_polygone)
        item_secteur.setZValue(AIRPORT_Z_VALUE)

        # 2. Sommets du secteur
        pen_sommet = QPen(Qt.NoPen)
        brush_sommet = QBrush(QColor("#EE0000"))
        rayon = 4
        for pt in self.points:
            sommet = self.scene.addEllipse(
                pt.x() - rayon, pt.y() - rayon, 2 * rayon, 2 * rayon,
                pen_sommet, brush_sommet
            )
            sommet.setZValue(2)

        # 3. Balises filtrées dans le secteur
        self.balises = list_balise
        # self.balises = [b for b in list_balise if b.in_sector(self.polygone_secteur)]
        for b in self.balises:
            self.scene.addItem(BaliseGraphicsItem(b))

        # 4. Avions de test (IMMOBILES)
        if list_avion is None:
            vols = [
                Flight("AFR123", Geometrie.Point(300, 150, 290), 290, 125),
                Flight("DLH456", Geometrie.Point(420, 200, 330), 360, 70),
                Flight("BAW789", Geometrie.Point(500, 300, 370), 450, 30),
                Flight("AFR321", Geometrie.Point(350, 300, 410), 520, 215),
            ]
            self.avions = [Visualisation(v) for v in vols]
        else:
            self.avions = list_avion

        for avion in self.avions:
            avion.setZValue(10)
            self.scene.addItem(avion)

        # Layout principal + barre de contrôle temporel
        layout = QVBoxLayout(self)
        layout.addWidget(self.view)
        layout.addLayout(self._creer_barre_temps())

        self.time_manager.time_changed.connect(self._on_time_changed)
        self.time_manager.send_initialization_signals()

    def _creer_barre_temps(self):
        barre = QHBoxLayout()

        btn_zoom_moins = QPushButton("-")
        btn_zoom_moins.clicked.connect(lambda: self.view.zoom_view(1 / 1.15))

        btn_zoom_plus = QPushButton("+")
        btn_zoom_plus.clicked.connect(lambda: self.view.zoom_view(1.15))

        btn_arriere_rapide = QPushButton("<<")
        btn_arriere_rapide.clicked.connect(lambda: self.time_manager.set_time_increment(-5))

        btn_arriere = QPushButton("<")
        btn_arriere.clicked.connect(lambda: self.time_manager.set_time_increment(-1))

        btn_play_pause = QPushButton("▶️ / ⏸️")
        btn_play_pause.clicked.connect(self.time_manager.play_pause)

        btn_avant = QPushButton(">")
        btn_avant.clicked.connect(lambda: self.time_manager.set_time_increment(1))

        btn_avant_rapide = QPushButton(">>")
        btn_avant_rapide.clicked.connect(lambda: self.time_manager.set_time_increment(5))

        slider_vitesse = QSlider(Qt.Horizontal)
        slider_vitesse.setMinimum(-10)
        slider_vitesse.setMaximum(10)
        slider_vitesse.setValue(self.time_manager.time_increment)
        slider_vitesse.valueChanged.connect(self.time_manager.set_time_increment)

        self.label_temps = QLabel("t = 0")
        self.label_vitesse = QLabel("v = 1")

        self.time_manager.time_changed.connect(lambda t: self.label_temps.setText(f"t = {t}"))
        self.time_manager.time_increment_changed.connect(
            lambda v: (slider_vitesse.setValue(v), self.label_vitesse.setText(f"v = {v}"))
        )

        for w in [
            btn_zoom_moins, btn_zoom_plus,
            btn_arriere_rapide, btn_arriere, btn_play_pause, btn_avant, btn_avant_rapide,
            slider_vitesse, self.label_vitesse, self.label_temps,
        ]:
            barre.addWidget(w)

        return barre

    def _on_time_changed(self, t: int):
        for avion in self.avions:
            if hasattr(avion.vol, "update_at_time"):
                avion.vol.update_at_time(t)
            avion.sync_from_flight()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    fenetre = FenetreSecteur(pt_secteur, Balise.genbal)
    fenetre.show()
    sys.exit(app.exec_())