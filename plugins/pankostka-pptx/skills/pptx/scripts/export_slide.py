"""Exportuje slide prezentace do PNG přes PowerPoint COM.

Prezentaci nejdřív zkopíruje do dočasného adresáře mimo synchronizovanou složku.
Soubor ve složce synchronizované se SharePointem (OneDrive) totiž PowerPoint přes COM
otevře jako URL ze SharePointu, tedy poslední nahranou verzi, ne tu na disku.

Použití (Windows s nainstalovaným PowerPointem):
    python export_slide.py <prezentace.pptx> <obrazek.png> [--slide 1] [--width 1600] [--height 900]
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

PS_EXPORT = r'''
param($pptx, $png, [int]$slide, [int]$width, [int]$height)
$app = New-Object -ComObject PowerPoint.Application
try {
    # ReadOnly, Untitled, WithWindow
    $p = $app.Presentations.Open($pptx, -1, 0, 0)
    try { $p.Slides.Item($slide).Export($png, 'PNG', $width, $height) }
    finally { $p.Close() }
}
finally {
    # PowerPoint, ve kterém má uživatel otevřené jiné prezentace, nechá běžet
    if ($app.Presentations.Count -eq 0) { $app.Quit() }
}
'''


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('pptx')
    ap.add_argument('png')
    ap.add_argument('--slide', type=int, default=1, help='číslo slidu, výchozí 1')
    ap.add_argument('--width', type=int, default=1600, help='šířka v pixelech, výchozí 1600')
    ap.add_argument('--height', type=int, default=900, help='výška v pixelech, výchozí 900 (slide 16:9)')
    a = ap.parse_args()

    shell = shutil.which('pwsh') or shutil.which('powershell')
    if not shell:
        sys.exit('Chybí pwsh ani powershell v PATH.')
    cil = os.path.abspath(a.png)
    with tempfile.TemporaryDirectory() as adresar:
        kopie = os.path.join(adresar, 'export.pptx')
        shutil.copyfile(a.pptx, kopie)
        skript = os.path.join(adresar, 'export.ps1')
        with open(skript, 'w', encoding='utf-8-sig') as f:
            f.write(PS_EXPORT)
        docasny = os.path.join(adresar, 'export.png')
        subprocess.run([shell, '-NoProfile', '-File', skript, kopie, docasny,
                        str(a.slide), str(a.width), str(a.height)], check=True)
        shutil.copyfile(docasny, cil)
    print(f'Hotovo: slide {a.slide} -> {cil}')


if __name__ == '__main__':
    main()
