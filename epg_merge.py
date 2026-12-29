
import gzip
import urllib.request
import xml.etree.ElementTree as ET

SOURCES = [
    "https://xmltvfr.fr/xmltv/xmltv_fr.xml.gz",
    "https://i.mjh.nz/PlutoTV/fr.xml.gz",
    "https://www.open-epg.com/files/switzerland.xml.gz",
]

channels = {}
programmes = {}
root_attributes = {}

for url in SOURCES:
    print("Téléchargement :", url)

    try:
        request = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=180) as response:
            data = response.read()

        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)

        root = ET.fromstring(data)

        root_attributes.update(root.attrib)

        for element in root:
            if element.tag == "channel":
                channel_id = element.get("id")
                if channel_id:
                    channels.setdefault(channel_id, element)

            elif element.tag == "programme":
                key = (
                    element.get("channel"),
                    element.get("start"),
                    element.get("stop"),
                    element.findtext("title", default="")
                )
                programmes.setdefault(key, element)

        print("Source intégrée avec succès.")

    except Exception as error:
        print("Erreur :", url, error)

if not channels and not programmes:
    raise RuntimeError("Aucune source XMLTV n'a pu être récupérée.")

tv = ET.Element("tv", root_attributes)

for element in channels.values():
    tv.append(element)

for element in programmes.values():
    tv.append(element)

xml_data = ET.tostring(
    tv,
    encoding="utf-8",
    xml_declaration=True
)

with open("guide.xml.gz", "wb") as output:
    with gzip.GzipFile(
        fileobj=output, mode="wb", mtime=0
    ) as gz:
        gz.write(xml_data)

print("Fusion terminée.")
print("Chaînes :", len(channels))
print("Programmes :", len(programmes))
print("Fichier créé : guide.xml.gz")
