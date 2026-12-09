import random as rd
import Fenetre_Secteur
import Geometrie
from PyQt5.QtCore import QPointF, Qt, QRect
from PyQt5.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF
from PyQt5.QtWidgets import QApplication, QWidget

nbtoalpha = { 1: "A", 2: "B", 3: "C", 4: "D", 5: "E", 6: "F", 7: "G", 8: "H", 9: "I", 10: "J", 11: "K", 12: "L", 13: "M", 14: "N", 15: "O", 16: "P", 17: "Q", 18: "R", 19: "S", 20: "T", 21: "U", 22: "V", 23: "W", 24: "X", 25: "Y", 26: "Z" }
LARGEUR_PEN = 1

class Balise:

    def __init__(self,point:Geometrie.Point):
        # Nom balise :
        nomballist=[]
        for k in range(5):
            nomballist.append(nbtoalpha[rd.randint(1,26)])
        nombal=nomballist[0]+nomballist[1]+nomballist[2]+nomballist[3]+nomballist[4]
        
        self.nom = nombal
        self.point = point

    def __repr__(self):
        return "Balise "+self.nom+" en "+str(self.point)

    def in_sector_balise(self,sector:Fenetre_Secteur):
        # Savoir si une balise est dans le secteur.
        pixmap = sector.grab(QRect(self.point.x, self.point.y, 1, 1))
        clr_fond = pixmap.toImage().pixelColor(0, 0)
        print(clr_fond.name())
        if clr_fond.name() == Fenetre_Secteur.secteur_clr:  #.name met au format #111111
            return True 
        else :
            return False    

    def draw_balise_contour(self,painter):
        painter.save()
        painter.translate(self.point.x,self.point.y)

        RAYON_TRIANGLE = 5
        balise_clr = "#FF00D0"

        pen = QPen(QColor(balise_clr),LARGEUR_PEN)
        brush = QBrush(QColor(balise_clr))

        # Triangle avec 3 coins.
        balise = QPolygonF([
            QPointF(0,-RAYON_TRIANGLE),
            QPointF(+RAYON_TRIANGLE, +RAYON_TRIANGLE),
            QPointF(-RAYON_TRIANGLE, +RAYON_TRIANGLE)])

        painter.setPen(pen)
        painter.setBrush(brush)
        painter.drawPolygon(balise)

        painter.restore()

    def draw_balise(self,painter):
        painter.save()
        painter.translate(self.point.x,self.point.y)

        RAYON_TRIANGLE=3
        balise_clr = "#FFFFFF"
        
        pen = QPen(QColor(balise_clr),LARGEUR_PEN)

        # Triangle avec 3 coins.
        balise = QPolygonF([
            QPointF(0,-RAYON_TRIANGLE),
            QPointF(+RAYON_TRIANGLE, +RAYON_TRIANGLE),
            QPointF(-RAYON_TRIANGLE, +RAYON_TRIANGLE)])

        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawPolygon(balise)

        painter.restore()

bal = Balise(Geometrie.Point(400,100))
print(bal)

genbal = []
for k in range(50):
    genbal.append(Balise(Geometrie.Point(rd.randint(210,630), rd.randint(60,380), 0)))














    
