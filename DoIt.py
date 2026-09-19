import os
import re

# === KONFIGURATION ===
WORKING_DIR = "."
KEEP_FILES = {"Home.asciidoc", "_sidebar.asciidoc", "_Footer.asciidoc"}
SIDEBAR_FILE = "SidebarTemplate.asciidoc"

# === SCHRITT 1: Alte .asciidoc-Dateien im Root löschen (außer Ausnahmen)
for file in os.listdir(WORKING_DIR):
    if file.endswith(".asciidoc") and file not in KEEP_FILES:
        file_path = os.path.join(WORKING_DIR, file)
        os.remove(file_path)
        print(f"🗑️ Gelöscht: {file}")

# === SCHRITT 2: Alle .adoc-Dateien in Unterordnern finden
adoc_files = []
for root, dirs, files in os.walk(WORKING_DIR):
    dirs[:] = [directory for directory in dirs if directory not in {".git", "SRCI.wiki"}]
    for file in files:
        if file.endswith(".adoc"):
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, WORKING_DIR)
            # Nur Unterverzeichnisse
            if "/" in rel_path or "\\" in rel_path:
                adoc_files.append((rel_path, full_path))

sidebar_entries = []

for rel_path, full_path in adoc_files:
    flat_name = rel_path.replace("/", "-").replace("\\", "-")
    if flat_name.endswith("-Content.adoc"):
        flat_name = flat_name.replace("-Content.adoc", ".asciidoc")
    else:
        flat_name = flat_name.replace(".adoc", ".asciidoc")
    target_file = os.path.join(WORKING_DIR, flat_name)

    # Anzeigename aus Pfad
    parts = rel_path.replace("\\", "/").split("/")
    display_name = parts[-2] if len(parts) >= 2 else os.path.splitext(parts[-1])[0]

    original_dir = os.path.dirname(rel_path).replace("\\", "/")

    with open(full_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Link-Anpassung im Dateitext (.adoc → .asciidoc + flach)
    content = re.sub(
        r'link:([.\w/-]+)\.adoc',
        lambda m: f"link:{m.group(1).replace('/', '-').replace('\\', '-')}.asciidoc",
        content,
    )

    # Bilder/Includes anpassen
    def adjust_media_path(match):
        directive = match.group(1)
        media_path = match.group(2)
        if media_path.startswith("http") or media_path.startswith("/"):
            return match.group(0)
        new_path = f"{original_dir}/{media_path}"
        return f"{directive}::{new_path}"

    content = re.sub(r'(image|include)::([.\w/-]+)', adjust_media_path, content)

    # Flach schreiben
    with open(target_file, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"✓ {rel_path} → {flat_name}")

    # === WICHTIG: Link in Sidebar OHNE Dateiendung
    flat_name_without_ext = os.path.splitext(flat_name)[0]
    sidebar_entries.append(f"- link:{flat_name_without_ext}[{display_name}]")

# === Sidebar schreiben
sidebar_path = os.path.join(WORKING_DIR, SIDEBAR_FILE)
with open(sidebar_path, "w", encoding="utf-8") as f:
    f.write("== Dokumentation\n\n")
    for entry in sorted(sidebar_entries):
        f.write(entry + "\n")

print(f"\n🧭 SidebarTemplate.asciidoc wurde erzeugt: {sidebar_path}")
print(f"📁 Alle Dateien wurden flach und verlinkbar in '{WORKING_DIR}/' abgelegt.")
