import json
import urllib
from typing import Callable, Any

from qgis.core import QgsTask

from .api_client import OpenMeteoClient


API_TIMEOUT = 10


class WeatherTask(QgsTask):
    def __init__(self, lat: float, lon: float, callback: Callable[[str, bool], None]):
        description = f"Fetching temperature: {lon:.5f} - {lat:.5f}"
        super().__init__(description, QgsTask.CanCancel)

        self.lat = lat
        self.lon = lon
        self.callback = callback

        self.result_msg: str | None = None

        self.api_client: OpenMeteoClient = OpenMeteoClient(timeout=API_TIMEOUT) 

    def run(self) -> bool:
        if self.isCanceled():
            return False

        try:
            temp = self.api_client.get_temperature(lat=self.lat, lon=self.lon)
            return self._handle_response(temp)
        except TimeoutError as e:
            self.result_msg = str(e)
        except ConnectionError as e:
            self.result_msg = str(e)
        except json.JSONDecodeError:
            self.result_msg = "Failed to parse API response as JSON"
        except Exception as e:
            self.result_msg = f"Weather API error: {str(e)}"
        
    def finished(self, result):
        if self.callback:
            msg = self.result_msg if self.result_msg else "Unknown error"
            self.callback(msg, result)

    def _handle_response(self, temp: float | None) -> bool:
        if temp:
            self.result_msg = f"For: {self.lat:.5f} - {self.lon:.5f} {temp}C"
            return True
        self.result_msg = "Weather API did not respond with temperature correctly"
        return False
