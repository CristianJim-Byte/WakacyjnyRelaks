#!/usr/bin/env python3
"""
=============================================================
  Template Cloner - Wakacyjny Relaks
  Duplica y personaliza el template para nuevos clientes
=============================================================

Uso:
  python clone_template.py --name "Sol y Playa" --phone "+34 600 123 456"
  python clone_template.py --name "Dream Travel" --config config.json
  python clone_template.py --interactive

Opciones:
  --name        Nombre del negocio (obligatorio si no --interactive)
  --phone       Teléfono principal
  --phone2      Teléfono secundario
  --email       Email de contacto
  --gold        Color primario/dorado (hex, ej: #c8a96e)
  --blue        Color secundario/azul (hex, ej: #0b1d3a)
  --coral       Color accent (hex, ej: #e07b54)
  --output      Carpeta de salida (default: ./clones/nombre-slug)
  --config      Archivo JSON con toda la configuración
  --interactive Modo interactivo (pregunta todo paso a paso)
"""

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path


# ── Configuración por defecto (valores de Wakacyjny Relaks) ──
DEFAULTS = {
    "original_name": "Wakacyjny Relaks",
    "original_subtitle": "Biuro Podróży",
    "original_phone": "+48 62 732 15 45",
    "original_phone2": "+48 602 127 234",
    "original_email": "biuro@wakacyjnyrelaks.pl",
    "original_domain": "www.wakacyjnyrelaks.pl",
    "original_facebook": "https://www.facebook.com/WakacyjnyRelaksGaleria",

    # Colores originales
    "original_gold": "#c8a96e",
    "original_gold_light": "#e0c992",
    "original_deep_blue": "#0b1d3a",
    "original_ocean": "#1565a0",
    "original_sand": "#f5efe6",
    "original_coral": "#e07b54",
}

# Archivos a ignorar al copiar
IGNORE_PATTERNS = [
    '.git', '__pycache__', 'node_modules', '.DS_Store',
    'clone_template.py', 'clones', 'originals', 'NuevasImagenes',
    'optimize-images.py', 'assign-photos.py',
    'gotur-html-documentations', 'claude_desktop_config.json',
]


def slugify(text):
    """Convierte texto a slug URL-safe"""
    text = text.lower().strip()
    text = re.sub(r'[àáâãäå]', 'a', text)
    text = re.sub(r'[èéêë]', 'e', text)
    text = re.sub(r'[ìíîï]', 'i', text)
    text = re.sub(r'[òóôõö]', 'o', text)
    text = re.sub(r'[ùúûü]', 'u', text)
    text = re.sub(r'[ñ]', 'n', text)
    text = re.sub(r'[ćč]', 'c', text)
    text = re.sub(r'[śšż]', 's', text)
    text = re.sub(r'[źž]', 'z', text)
    text = re.sub(r'[łl]', 'l', text)
    text = re.sub(r'[^a-z0-9]+', '-', text)
    return text.strip('-')


def hex_to_rgb(hex_color):
    """#c8a96e → '200, 169, 110'"""
    h = hex_color.lstrip('#')
    return f"{int(h[0:2], 16)}, {int(h[2:4], 16)}, {int(h[4:6], 16)}"


def copy_template(src, dst):
    """Copia el template ignorando archivos innecesarios"""
    if os.path.exists(dst):
        print(f"  ⚠️  La carpeta {dst} ya existe. ¿Sobreescribir? (s/n): ", end='')
        if input().strip().lower() != 's':
            print("  Cancelado.")
            sys.exit(0)
        shutil.rmtree(dst)

    def ignore_fn(directory, files):
        return [f for f in files if f in IGNORE_PATTERNS]

    shutil.copytree(src, dst, ignore=ignore_fn)
    print(f"  ✅ Template copiado a: {dst}")


def replace_in_file(filepath, replacements):
    """Reemplaza texto en un archivo"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
    except (UnicodeDecodeError, PermissionError):
        return 0

    count = 0
    for old, new in replacements:
        occurrences = content.count(old)
        if occurrences > 0:
            content = content.replace(old, new)
            count += occurrences

    if count > 0:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

    return count


def personalize(dst, config):
    """Aplica todas las personalizaciones al template clonado"""

    # Construir lista de reemplazos
    replacements = []

    # Nombre del negocio
    name = config.get('name', DEFAULTS['original_name'])
    subtitle = config.get('subtitle', DEFAULTS['original_subtitle'])
    replacements.append((DEFAULTS['original_name'], name))
    replacements.append(('Wakacyjny Relaks', name))  # variante sin "Biuro Podróży"
    replacements.append(('WAKACYJNY', name.split()[0].upper() if name else 'BRAND'))
    replacements.append(('RELAKS', name.split()[-1].upper() if len(name.split()) > 1 else 'TRAVEL'))

    # Preloader brand text
    replacements.append(('<span class="wr-preloader__name">Wakacyjny</span>',
                        f'<span class="wr-preloader__name">{name.split()[0] if name else "Brand"}</span>'))
    replacements.append(('<span class="wr-preloader__surname">RELAKS</span>',
                        f'<span class="wr-preloader__surname">{name.split()[-1].upper() if len(name.split()) > 1 else "TRAVEL"}</span>'))

    # Teléfonos
    if config.get('phone'):
        replacements.append((DEFAULTS['original_phone'], config['phone']))
        replacements.append(('+48627321545', config['phone'].replace(' ', '').replace('-', '')))
    if config.get('phone2'):
        replacements.append((DEFAULTS['original_phone2'], config['phone2']))
        replacements.append(('+48602127234', config['phone2'].replace(' ', '').replace('-', '')))

    # Email
    if config.get('email'):
        replacements.append((DEFAULTS['original_email'], config['email']))

    # Dominio
    if config.get('domain'):
        replacements.append((DEFAULTS['original_domain'], config['domain']))
        replacements.append(('wakacyjnyrelaks.pl', config['domain']))

    # Facebook
    if config.get('facebook'):
        replacements.append((DEFAULTS['original_facebook'], config['facebook']))

    # Colores
    if config.get('gold'):
        replacements.append((DEFAULTS['original_gold'], config['gold']))
        replacements.append(('200, 169, 110', hex_to_rgb(config['gold'])))
    if config.get('gold_light'):
        replacements.append((DEFAULTS['original_gold_light'], config['gold_light']))
    if config.get('deep_blue'):
        replacements.append((DEFAULTS['original_deep_blue'], config['deep_blue']))
        replacements.append(('11, 29, 58', hex_to_rgb(config['deep_blue'])))
    if config.get('ocean'):
        replacements.append((DEFAULTS['original_ocean'], config['ocean']))
    if config.get('sand'):
        replacements.append((DEFAULTS['original_sand'], config['sand']))
    if config.get('coral'):
        replacements.append((DEFAULTS['original_coral'], config['coral']))

    # Aplicar reemplazos a todos los archivos HTML, CSS, JS, SVG, JSON
    total_replacements = 0
    file_count = 0
    extensions = {'.html', '.css', '.js', '.svg', '.json', '.xml', '.txt'}

    for root, dirs, files in os.walk(dst):
        for fname in files:
            ext = Path(fname).suffix.lower()
            if ext in extensions:
                filepath = os.path.join(root, fname)
                count = replace_in_file(filepath, replacements)
                if count > 0:
                    total_replacements += count
                    file_count += 1

    return total_replacements, file_count


def interactive_mode():
    """Modo interactivo paso a paso"""
    print("\n🌴 ═══════════════════════════════════════════")
    print("   Template Cloner - Modo Interactivo")
    print("═══════════════════════════════════════════════\n")

    config = {}

    config['name'] = input("  📋 Nombre del negocio: ").strip()
    if not config['name']:
        print("  ❌ El nombre es obligatorio.")
        sys.exit(1)

    config['subtitle'] = input(f"  📝 Subtítulo (Enter = 'Biuro Podróży'): ").strip() or "Biuro Podróży"
    config['phone'] = input("  📞 Teléfono principal: ").strip() or None
    config['phone2'] = input("  📱 Teléfono secundario (Enter = saltar): ").strip() or None
    config['email'] = input("  ✉️  Email: ").strip() or None
    config['domain'] = input("  🌐 Dominio web (ej: www.tusitio.com): ").strip() or None
    config['facebook'] = input("  📘 URL Facebook (Enter = saltar): ").strip() or None

    print("\n  🎨 Colores (Enter = mantener los actuales):")
    config['gold'] = input(f"     Primario/dorado ({DEFAULTS['original_gold']}): ").strip() or None
    config['deep_blue'] = input(f"     Azul profundo ({DEFAULTS['original_deep_blue']}): ").strip() or None
    config['coral'] = input(f"     Accent/coral ({DEFAULTS['original_coral']}): ").strip() or None

    # Limpiar None values
    config = {k: v for k, v in config.items() if v is not None}

    return config


def main():
    parser = argparse.ArgumentParser(
        description='🌴 Clona y personaliza el template Wakacyjny Relaks',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  %(prog)s --name "Sol y Playa" --phone "+34 600 123 456" --email "info@solyplaya.es"
  %(prog)s --name "Dream Travel" --gold "#d4af37" --blue "#1a1a2e"
  %(prog)s --config mi_cliente.json
  %(prog)s --interactive
        """
    )

    parser.add_argument('--name', help='Nombre del negocio')
    parser.add_argument('--subtitle', help='Subtítulo (default: Biuro Podróży)')
    parser.add_argument('--phone', help='Teléfono principal')
    parser.add_argument('--phone2', help='Teléfono secundario')
    parser.add_argument('--email', help='Email de contacto')
    parser.add_argument('--domain', help='Dominio web')
    parser.add_argument('--facebook', help='URL Facebook')
    parser.add_argument('--gold', help='Color primario (hex)')
    parser.add_argument('--gold-light', dest='gold_light', help='Color primario claro (hex)')
    parser.add_argument('--blue', dest='deep_blue', help='Color azul profundo (hex)')
    parser.add_argument('--ocean', help='Color océano (hex)')
    parser.add_argument('--sand', help='Color arena (hex)')
    parser.add_argument('--coral', help='Color accent (hex)')
    parser.add_argument('--output', help='Carpeta de salida')
    parser.add_argument('--config', help='Archivo JSON de configuración')
    parser.add_argument('--interactive', action='store_true', help='Modo interactivo')

    args = parser.parse_args()

    # Determinar directorio fuente (donde está este script)
    src_dir = os.path.dirname(os.path.abspath(__file__))

    # Modo interactivo
    if args.interactive:
        config = interactive_mode()
    # Modo config JSON
    elif args.config:
        with open(args.config, 'r') as f:
            config = json.load(f)
    # Modo CLI args
    elif args.name:
        config = {k: v for k, v in vars(args).items()
                  if v is not None and k not in ('output', 'config', 'interactive')}
    else:
        parser.print_help()
        print("\n  ❌ Usa --name, --config o --interactive")
        sys.exit(1)

    name = config.get('name', 'New Project')
    slug = slugify(name)
    output_dir = args.output or os.path.join(src_dir, 'clones', slug)

    print(f"\n🌴 ═══════════════════════════════════════════")
    print(f"   Clonando template para: {name}")
    print(f"═══════════════════════════════════════════════\n")

    # Paso 1: Copiar
    print("📁 Paso 1/3: Copiando template...")
    copy_template(src_dir, output_dir)

    # Paso 2: Personalizar
    print("✏️  Paso 2/3: Personalizando...")
    total, files = personalize(output_dir, config)
    print(f"  ✅ {total} reemplazos en {files} archivos")

    # Paso 3: Generar config de referencia
    print("💾 Paso 3/3: Guardando configuración...")
    config_path = os.path.join(output_dir, 'project-config.json')
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    print(f"  ✅ Configuración guardada en: project-config.json")

    # Resumen
    print(f"\n{'═' * 50}")
    print(f"  🎉 ¡Template clonado con éxito!")
    print(f"  📂 Ubicación: {output_dir}")
    print(f"  📄 Abre index.html para ver el resultado")

    # Calcular tamaño
    total_size = sum(
        os.path.getsize(os.path.join(dirpath, filename))
        for dirpath, _, filenames in os.walk(output_dir)
        for filename in filenames
    )
    print(f"  💾 Tamaño total: {total_size / (1024*1024):.1f} MB")
    print(f"{'═' * 50}\n")


if __name__ == '__main__':
    main()
