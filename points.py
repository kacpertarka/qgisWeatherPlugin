from typing import Callable

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QCursor
from qgis.gui import QgsMapToolEmitPoint, QgsMapCanvas, QgsMapMouseEvent
from qgis.core import (
    QgsProject, 
    QgsCoordinateReferenceSystem, 
    QgsCoordinateTransform, 
    QgsPointXY,
    QgsCsException,
    QgsMessageLog,
    Qgis
)


class WeatherPoint(QgsMapToolEmitPoint):
    def __init__(self, canvas: QgsMapCanvas, callback: Callable[[float, float], None]):
        self.canvas = canvas
        super().__init__(self.canvas)

        self.callback = callback

        self.setCursor(QCursor(Qt.CrossCursor))

    
    def canvasReleaseEvent(self, event: QgsMapMouseEvent) -> None:
        points = self.toMapCoordinates(event.pos())
        
        crs_src = self.canvas.mapSettings().destinationCrs()
        crs_dest = QgsCoordinateReferenceSystem("EPSG:4326")
    
        project = QgsProject.instance()
        xform = QgsCoordinateTransform(crs_src, crs_dest, project)
        
        try:
            point_wgs: QgsPointXY = xform.transform(points)
            self.callback(point_wgs.y(), point_wgs.x())
        except QgsCsException as e:
            QgsMessageLog.logMessage(
                f"Transformation to EPSG:4326 failed: {str(e)}",
                "WeatherPlugin", 
                Qgis.Warning
            )
        except Exception as e:
            QgsMessageLog.logMessage(
                f"Unexpected error on map click: {str(e)}", 
                "WeatherPlugin", 
                Qgis.Critical
            )
