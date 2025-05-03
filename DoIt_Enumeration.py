import os
import xml.etree.ElementTree as ET
from pathlib import Path

# === 📝 KONFIGURATION: Quelldatei und Zielverzeichnis ===================
XML_DATEI = "C:/Users/bth3ho/Documents/GitHub/SRCI/RobotLibrary.xml"            # <--- HIER anpassen
AUSGABE_ORDNER = "./Enumerations"          # <--- HIER anpassen
# ========================================================================

def sanitize_filename(name):
    return name.replace("/", "_").replace("\\", "_")

def parse_plcopen_xml(xml_path, output_base):
    tree = ET.parse(xml_path)
    root = tree.getroot()
    
    # Verwende den richtigen Namespace aus deiner XML
    ns = {'plc': 'http://www.plcopen.org/xml/tc6_0200'}

    def walk_folders(parent, current_path):
        for folder in parent.findall('plc:folder', ns):
            name = folder.get('name')
            sub_path = current_path / sanitize_filename(name)
            walk_folders(folder, sub_path)
        
        for data_type in parent.findall('plc:dataTypes/plc:dataType', ns):
            parse_data_type(data_type, current_path)

    def parse_data_type(data_type, folder_path):
        name = data_type.get('name')
        struct = data_type.find('plc:structure', ns)
        enum = data_type.find('.//plc:enum', ns)

        if struct is not None:
            entries = []
            for var in struct.findall('plc:variable', ns):
                var_name = var.get('name')
                type_el = var.find('plc:type/plc:derived', ns)
                var_type = type_el.get('name') if type_el is not None else "?"
                init = var.findtext('plc:initialValue/plc:simpleValue', default='')
                comment = var.findtext('plc:documentation', default='').strip()
                entries.append((var_name, var_type, init, comment))
            write_struct_asciidoc(folder_path, name, entries)
            print(f"📝 Struktur exportiert: {name}")

        elif enum is not None:
            entries = []
            doc_map = {}

            # Zusatz-Doku aus addData lesen
            for add_data in data_type.findall('plc:addData/plc:data', ns):
                if "enumvaluedocumentation" in add_data.attrib.get('name', ''):
                    for enum_doc in add_data.findall('.//plc:EnumValue', ns):
                        name_el = enum_doc.find('plc:Name', ns)
                        doc_el = enum_doc.find('.//{http://www.w3.org/1999/xhtml}xhtml')
                        if name_el is not None and doc_el is not None:
                            doc_map[name_el.text] = doc_el.text.strip()

            for val in enum.findall('.//plc:value', ns):
                val_name = val.get('name')
                init = val.get('value')
                comment = doc_map.get(val_name, "")
                entries.append((val_name, init, comment))
            write_enum_asciidoc(folder_path, name, entries)
            print(f"📑 Enumeration exportiert: {name}")

    def write_struct_asciidoc(path, name, entries):
        full_path = output_base / path
        full_path.mkdir(parents=True, exist_ok=True)
        with open(full_path / f"{name}.adoc", "w", encoding="utf-8") as f:
            f.write(f"= Struktur: {name}\n\n")
            f.write("|===\n")
            f.write("|Name |Type |Initial-Value |Comment\n")
            for var_name, var_type, init, comment in entries:
                f.write(f"|{var_name} |{var_type} |{init} |{comment}\n")
            f.write("|===\n")

    def write_enum_asciidoc(path, name, entries):
        full_path = output_base / path
        full_path.mkdir(parents=True, exist_ok=True)
        with open(full_path / f"{name}.adoc", "w", encoding="utf-8") as f:
            f.write(f"= Enumeration: {name}\n\n")
            f.write("|===\n")
            f.write("|EnumItem |Initial-Value |Comment\n")
            for val_name, init, comment in entries:
                f.write(f"|{val_name} |{init} |{comment}\n")
            f.write("|===\n")

    types = root.find('.//plc:types', ns)
    if types is not None:
        print("✅ Typen gefunden, starte Verarbeitung …")
        walk_folders(types, Path())
    else:
        print("❌ Keine <types> gefunden – überprüfe Namespace oder XML-Struktur!")

if __name__ == "__main__":
    parse_plcopen_xml(XML_DATEI, Path(AUSGABE_ORDNER))
