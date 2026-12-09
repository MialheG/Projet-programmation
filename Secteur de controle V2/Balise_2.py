import random as rd
from PyQt5.QtCore import QPointF, Qt
from PyQt5.QtGui import QColor, QPainter, QPen, QPolygonF
import Geometrie
import Fenetre_Secteur_2
from Fenetre_Secteur_2 import pt_secteur

nb_to_alpha = {
    1: "A", 2: "B", 3: "C", 4: "D", 5: "E", 6: "F", 7: "G", 8: "H", 9: "I",
    10: "J", 11: "K", 12: "L", 13: "M", 14: "N", 15: "O", 16: "P", 17: "Q",
    18: "R", 19: "S", 20: "T", 21: "U", 22: "V", 23: "W", 24: "X", 25: "Y", 26: "Z"
}

LARGEUR_PEN = 1
RAYON_TRIANGLE = 3
NOMBRE_BALISE = 6

class Balise:

    def __init__(self, point: Geometrie.Point):
        # Nom balise :
        nomballist = []
        for k in range(5):
            nomballist.append(nb_to_alpha[rd.randint(1, 26)])
        nombal = nomballist[0] + nomballist[1] + nomballist[2] + nomballist[3] + nomballist[4]

        self.nom = nombal
        self.point = point

    def __repr__(self):
        return "Balise " + self.nom + " en " + str(self.point)

    def in_sector(self, polygone_secteur: QPolygonF):
        # Utilisation de la règle Odd-Even qui compte le nombre d'intersections pour savoir si un point est dans le secteur.
        # PAIR = Point EXTERIEUR
        # IMPAIR = Point INTERIEUR
        return polygone_secteur.containsPoint(QPointF(self.point.x, self.point.y), Qt.OddEvenFill)

    def draw_balise(self, painter):
        painter.save()
        painter.translate(self.point.x, self.point.y)

        balise_clr = "#FFFFFF"
        pen = QPen(QColor(balise_clr), LARGEUR_PEN)

        # Triangle avec 3 coins.
        balise = QPolygonF([
            QPointF(0, -RAYON_TRIANGLE),
            QPointF(+RAYON_TRIANGLE, +RAYON_TRIANGLE),
            QPointF(-RAYON_TRIANGLE, +RAYON_TRIANGLE)
        ])

        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawPolygon(balise)

        painter.restore()


bal = Balise(Geometrie.Point(400, 100))
polygone_secteur = QPolygonF([QPointF(pt.x, pt.y) for pt in pt_secteur])
genbal = []
n = 0

while n < NOMBRE_BALISE:
    b = Balise(Geometrie.Point(rd.randint(210, 630), rd.randint(60, 380), 0))
    dans_secteur = b.in_sector(polygone_secteur)
    if dans_secteur:
        genbal.append(b)
        n += 1
    else:
        genbal.append(b)

print(genbal)