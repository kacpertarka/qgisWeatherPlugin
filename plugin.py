from qgis.PyQt.QtWidgets import QAction
from qgis.core import Qgis, QgsApplication, QgsTask 

from .points import WeatherPoint
from .task import WeatherTask


class WeatherPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.canvas = iface.mapCanvas()

        self.tool: WeatherPoint | None = None
        self.action: QAction | None = None

    def initGui(self) -> None:
        icon = QgsApplication.getThemeIcon("/mActionAdd.svg")

        self.action = QAction(icon, "Check temperature", self.iface.mainWindow())
        self.action.setCheckable(True)
        self.action.triggered.connect(self.run)

        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu("&Weather", self.action)

        self.tool = WeatherPoint(self.canvas, self.handle_click)

        self.active_tasks: list[WeatherTask] = []

    def unload(self) -> None:
        if self.action:
            self.iface.removePluginMenu("&Weather", self.action)
            self.iface.removeToolBarIcon(self.action)

        if self.tool:
            self.tool.deactivat()

        for task in self.active_tasks:
            task.cancel()
        self.active_tasks.clear()

    def run(self) -> None:
        if not self.action or not self.tool:
            return
        
        if self.action.isChecked():
            self.canvas.setMapTool(self.tool)
            self.iface.messageBar().pushMessage(
                "Info", "Click on the map to download the weather forecast", level=Qgis.Info
            )
        else:
            self.canvas.unsetMapTool(self.tool)

    def handle_click(self, lat: float, lon: float) -> None:
        self.iface.messageBar().pushMessage(
            "Requesting...", f"Fetching: {lat:.5f}, {lon:.5f}", level=Qgis.Info
        )

        task = WeatherTask(lat, lon, self.display_result)

        self.active_tasks.append(task)

        task.taskCompleted.connect(lambda: self.remove_task(task))
        task.taskTerminated.connect(lambda: self.remove_task(task))
        
        QgsApplication.taskManager().addTask(task)

    def display_result(self, message: str, success: bool) -> None:
        level = Qgis.Success if success else Qgis.Critical
        self.iface.messageBar().pushMessage(
            "Weather API message", message, level=level
        )

    def remove_task(self, task: WeatherTask) -> None:
        if task in self.active_tasks:
            self.active_tasks.remove(task)
