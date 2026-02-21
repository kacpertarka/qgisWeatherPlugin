import json
import urllib.parse
from typing import Any
from qgis.core import QgsNetworkAccessManager
from PyQt5.QtNetwork import QNetworkRequest
from PyQt5.QtCore import QUrl, QEventLoop, QTimer

class OpenMeteoClient:
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.base_url = "https://api.open-meteo.com/v1/forecast"

        self.manager = QgsNetworkAccessManager.instance()

    def get_temperature(self, lat: float, lon: float) -> float | None:
        url = self._prepare_url(lat, lon)

        data = self._fetch_api_data(url)
        weather: dict[str, Any] = data.get("current_weather", {})
        return weather.get("temperature")

    def _prepare_url(self, lat: float, lon: float) -> str:
        params = urllib.parse.urlencode({
            "latitude": lat,
            "longitude": lon,
            "current_weather": "true"
        })
        return f"{self.base_url}?{params}"

    def _fetch_api_data(self, url: str) -> dict[str, Any]:
        request = QNetworkRequest(QUrl(url))
        
        loop = QEventLoop()
        reply = self.manager.get(request)
        
        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(loop.quit)
        timer.start(self.timeout * 1000) 
        
        reply.finished.connect(loop.quit)
        loop.exec_() 
        
        if not timer.isActive():
            reply.abort()
            reply.deleteLater()
            raise TimeoutError(f"Request timed out after {self.timeout}s")
        
        timer.stop()
        if reply.error() != 0:
            error_msg = reply.errorString()
            reply.deleteLater()
            raise ConnectionError(f"Network/HTTP Error: {error_msg}")
            
        raw_data = bytes(reply.readAll()).decode("utf-8")
        reply.deleteLater()
        
        return json.loads(raw_data)