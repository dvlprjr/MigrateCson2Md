import cson
import os
import json
import re

FOLDERS_JSON_PATH = './Headers/Headers.json'
CSON_INPUT_DIR = './Archivos'
MARKDOWN_OUTPUT_DIR = './Migracion_Joplin'

def sanitize_filename(title):
    safe_title = re.sub(r'[<>:"/\\|?*]', '-', title)
    return safe_title[:100].strip().replace(' ', '_')

def load_folder_map(json_path):
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            folders_data = json.load(f)
        folder_map = {folder['key']: folder['name'] for folder in folders_data.get('folders', [])}
        print(f"{len(folder_map)} carpetas mapeadas desde '{json_path}'.")
        return folder_map
    except FileNotFoundError:
        print(f"Error: Archivo de cabeceras no encontrado en '{json_path}'.")
        return {}
    except json.JSONDecodeError:
        print(f"Error: El archivo '{json_path}' no es un JSON válido.")
        return {}
    except Exception as e:
        print(f"Error inesperado al cargar carpetas: {e}")
        return {}

def convert_cson_to_markdown(cson_file_path, output_dir, folder_map):
    default_title = os.path.basename(cson_file_path).replace('.cson', '')
    try:
        with open(cson_file_path, 'r', encoding='utf-8') as f:
            cson_content = f.read()
        note_data = cson.loads(cson_content)

        title = note_data.get('title', default_title)
        folder_key = note_data.get('folder', 'default')
        tags = note_data.get('tags', [])

        full_content = []
        if note_data.get('snippets') and isinstance(note_data['snippets'], list):
            for i, snippet in enumerate(note_data['snippets']):
                snippet_content = snippet.get('content', '')
                snippet_name = snippet.get('name', f"Snippet-{i+1}")
                full_content.append(f"## {snippet_name}\n\n")
                full_content.append(snippet_content)
                full_content.append("\n\n")
        final_content = "".join(full_content).strip()
        if not final_content:
            final_content = "Contenido no encontrado en los snippets."

        folder_name = folder_map.get(folder_key, 'Notas_Sin_Carpeta')
        if any(kw in folder_name.lower() for kw in ['sql', 'bt', 'tsql', 'procedimientos', 'joins']) or note_data.get('type') == 'SNIPPET_NOTE':
            lang = 'sql'
        else:
            lang = 'markdown'

        markdown_filename = f"{sanitize_filename(title)}.md"
        final_output_path = os.path.join(output_dir, folder_name)
        os.makedirs(final_output_path, exist_ok=True)
        full_markdown_path = os.path.join(final_output_path, markdown_filename)

        yaml_front_matter = f"""---
title: {json.dumps(title)}
tags: {json.dumps(tags)}
created_at: {note_data.get('createdAt', '')}
updated_at: {note_data.get('updatedAt', '')}
boostnote_folder_key: {folder_key}
---
"""
        markdown_content_single_block = f"""{yaml_front_matter}
# {title}

```{lang}
{final_content}
```
"""
        with open(full_markdown_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content_single_block)
        print(f"Migrado: '{title}' -> '{folder_name}/{markdown_filename}'")
    except Exception as e:
        print(f"Error al procesar '{cson_file_path}': {e}. Omitiendo archivo.")

if __name__ == "__main__":
    folder_map = load_folder_map(FOLDERS_JSON_PATH)
    if not folder_map:
        print("No se puede continuar la migración sin un mapa de carpetas válido.")
    else:
        print("\n--- Iniciando Migración de Archivos CSON ---")
        cson_found = False
        for root, _, files in os.walk(CSON_INPUT_DIR):
            for file_name in files:
                if file_name.endswith('.cson'):
                    cson_found = True
                    cson_path = os.path.join(root, file_name)
                    convert_cson_to_markdown(cson_path, MARKDOWN_OUTPUT_DIR, folder_map)
        if not cson_found:
            print(f"No se encontraron archivos .cson en el directorio '{CSON_INPUT_DIR}'.")
        print(f"\nProceso de migración completado. Archivos listos en la carpeta '{MARKDOWN_OUTPUT_DIR}'.")