import os
from java.io import BufferedReader, InputStreamReader
from java.net import URL
from java.nio.file import Files, Paths, StandardCopyOption
from javax.swing import JOptionPane
from org.openstreetmap.josm.gui import MainApplication

COLAB_URL = "Paste your Cloudflare URL here"  
SAVE_PATH = "C:/Temp/nbcu_driveways.geojson"

# Size of the area sent to Colab, in degrees (0.0019 is about 190 m).
# Keep this at or below TILE_DEG in the Colab script.
MAX_SPAN = 0.0019


def read_stream(stream):
    """Read a Java InputStream into a Python string (used for server error messages)."""
    if stream is None:
        return ""
    reader = BufferedReader(InputStreamReader(stream, "UTF-8"))
    lines = []
    line = reader.readLine()
    while line is not None:
        lines.append(line)
        line = reader.readLine()
    reader.close()
    return "\n".join(lines)


map_frame = MainApplication.getMap()
map_view = map_frame.mapView if map_frame is not None else None

if map_view is None:
    JOptionPane.showMessageDialog(None, "Open a map/imagery layer and zoom into the client area first.")
else:
    bounds = map_view.getLatLonBounds(map_view.getBounds())

   
    cx = (bounds.getMinLon() + bounds.getMaxLon()) / 2.0
    cy = (bounds.getMinLat() + bounds.getMaxLat()) / 2.0
    half = MAX_SPAN / 2.0
    min_lon = max(bounds.getMinLon(), cx - half)
    max_lon = min(bounds.getMaxLon(), cx + half)
    min_lat = max(bounds.getMinLat(), cy - half)
    max_lat = min(bounds.getMaxLat(), cy + half)

    url_str = (
        COLAB_URL
        + "/detect?min_lon=" + str(min_lon)
        + "&min_lat=" + str(min_lat)
        + "&max_lon=" + str(max_lon)
        + "&max_lat=" + str(max_lat)
        + "&prompt=driveway"
    )

    try:
        target_path = Paths.get(SAVE_PATH)
        if target_path.getParent() is not None:
            Files.createDirectories(target_path.getParent())

        conn = URL(url_str).openConnection()
        conn.setConnectTimeout(15000)
        conn.setReadTimeout(120000)

        code = conn.getResponseCode()
        if code == 200:
            Files.copy(conn.getInputStream(), target_path, StandardCopyOption.REPLACE_EXISTING)
            JOptionPane.showMessageDialog(
                None,
                "Done! Open " + SAVE_PATH + " in JOSM (File > Open...) to review.\n"
                "Area sent: " + str(round(min_lon, 5)) + "," + str(round(min_lat, 5))
                + " to " + str(round(max_lon, 5)) + "," + str(round(max_lat, 5))
            )
        else:
            message = read_stream(conn.getErrorStream())
            JOptionPane.showMessageDialog(
                None,
                "Colab returned HTTP " + str(code) + ".\n\n" + message[:500]
                + "\n\nAlso check your Colab cell output."
            )
    except Exception as e:
        JOptionPane.showMessageDialog(None, "Error connecting to Colab: " + str(e))

