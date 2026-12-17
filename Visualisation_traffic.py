from PyQt5.QtCore import QPointF, QRectF, Qt, QLineF
from PyQt5.QtGui import QColor, QPen, QPolygonF
from PyQt5.QtWidgets import QGraphicsItem
from Traffic_2 import Flight
import math as m

# Couleur de base test.
COULEUR_AVION = QColor("#000000")

# Dictionnaire des couleurs en fonction des niveaux de vol.
dict_clr = {
    290: QColor("#9DFF00"),
    300: QColor("#00FF15"),
    310: QColor("#00FF62"),
    320: QColor("#00FFAE"),
    330: QColor("#00FFD0"),
    340: QColor("#00E5FF"),
    350: QColor("#00BFFF"),
    360: QColor("#0084FF"),
    370: QColor("#002AFF"),
    380: QColor("#6200FF"),
    390: QColor("#9000FF"),
    400: QColor("#E100FF"),
    410: QColor("#FF00E1")
}

# Couleurs situations critiques.
warning_clr = QColor("#FF6200")
danger_clr = QColor("#DF0000")

# Constantes de base.
LARGEUR_PEN = 1
NO_PEN = QPen(Qt.NoPen)
RAYON_LOSANGE = 3
FACTEUR_VITESSE = 0.07


class Visualisation(QGraphicsItem):

    def __init__(self, vol: Flight):
        super().__init__()
        self.vol = vol
        self.sync_from_flight()

    def sync_from_flight(self):
        """Synchronise la position et l'orientation de l'item avec l'objet Flight."""
        self.prepareGeometryChange()
        self.setPos(self.vol.position.x, self.vol.position.y)
        self.setRotation(self.vol.heading)
        self.update()

    # Couleur = f(FL).
    def get_color_FL(self):
        if self.vol.position.z <= 29499:
            return dict_clr[290]
        elif 29500 < self.vol.position.z <= 30499:
            return dict_clr[300]
        elif 30500 < self.vol.position.z <= 31499:
            return dict_clr[310]
        elif 31500 < self.vol.position.z <= 32499:
            return dict_clr[320]
        elif 32500 < self.vol.position.z <= 33499:
            return dict_clr[330]
        elif 33500 < self.vol.position.z <= 34499:
            return dict_clr[340]
        elif 34500 < self.vol.position.z <= 35499:
            return dict_clr[350]
        elif 35500 < self.vol.position.z <= 36499:
            return dict_clr[360]
        elif 36500 < self.vol.position.z <= 37499:
            return dict_clr[370]
        elif 37500 < self.vol.position.z <= 38499:
            return dict_clr[380]
        elif 38500 < self.vol.position.z <= 39499:
            return dict_clr[390]
        elif 39500 < self.vol.position.z <= 40499:
            return dict_clr[400]
        elif 40500 < self.vol.position.z <= 41000:
            return dict_clr[410]
        return dict_clr[410]

    # Attribue la couleur au stylo.
    def get_pen(self):
        return QPen(self.get_color_FL(), LARGEUR_PEN)

    # Dessine les avions (losange + Vecteur vitesse).
    def draw_plane(self, painter):
        painter.save()
        # painter.rotate(self.vol.heading)

        pen = self.get_pen()

        # Losange avec 4 coins.
        losange = QPolygonF([
            QPointF(0, -RAYON_LOSANGE),
            QPointF(RAYON_LOSANGE * 0.75, 0),
            QPointF(0, RAYON_LOSANGE),
            QPointF(-RAYON_LOSANGE * 0.75, 0)
        ])

        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawPolygon(losange)

        # Vecteur vitesse partant du coin avant.
        longueur_vecteur = max(0.0, self.vol.speed * FACTEUR_VITESSE)
        vecteur = QLineF(
            QPointF(0, -RAYON_LOSANGE),
            QPointF(0, -RAYON_LOSANGE - longueur_vecteur)
        )
        painter.drawLine(vecteur)

        painter.restore()

    def boundingRect(self) -> QRectF:
        longueur_vecteur = max(0.0, self.vol.speed * FACTEUR_VITESSE)
        rayon_max = RAYON_LOSANGE + longueur_vecteur + 6
        return QRectF(-rayon_max, -rayon_max, 2 * rayon_max, 2 * rayon_max)

    def paint(self, painter, option, widget=None):
        self.draw_plane(painter)

    def avancer(self,dt:float):
        hdg_rad = m.radians(self.vol.heading) - (m.pi)/2
        vitesse_px = self.vol.speed*FACTEUR_VITESSE
        self.vol.position.x += vitesse_px*m.cos(hdg_rad)*dt
        self.vol.position.y += vitesse_px*m.sin(hdg_rad)*dt
        self.setPos(self.vol.position.x,self.vol.position.y)