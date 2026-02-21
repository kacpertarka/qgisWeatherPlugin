

def classFactory(iface):
    from .plugin import WeatherPlugin
    return WeatherPlugin(iface)