"""Namluví audio ikon v prezentaci podle textů v poznámkách ke slidu.

Zdrojem je text v poznámkách, audio se z něj vždy vygeneruje znovu. Řádek poznámek
ve tvaru `<název ikony>: <text>` patří ikoně, jejíž tvar se jmenuje `Audio <název ikony>`
(název tvaru je vidět v podokně Výběr v PowerPointu). Ostatní řádky poznámek se ignorují.

Skript nemění tvary ani jejich umístění, jen v souboru .pptx vymění nahrávky
(ppt/media/*.mp3), na které ikony odkazují. Čte .pptx jako zip jen standardní knihovnou.

Hlas: Microsoft Jakub přes System.Speech v PowerShellu 7 (Windows PowerShell 5.1 český
hlas nevidí), zrychlení 1,2x přes ffmpeg. Zkratky se před namluvením přepíšou podle
slovníku výslovnosti: obecné jsou v VYSLOVNOST níže, projektové v souboru vyslovnost.txt
vedle prezentace nebo v souboru z přepínače --vyslovnost (řádky `ZKRATKA = výslovnost`).

Použití (PowerPoint nesmí mít soubor otevřený):
    python namluvit_poznamky.py <prezentace.pptx> [--slide 1] [--vyslovnost soubor.txt] [--dry-run]
"""
import argparse
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

HLAS = 'Microsoft Jakub'
TEMPO = 1.2
VYSLOVNOST = {
    'VS': 'variabilní symbol',
    'PDF': 'pé dé ef',
    'DPH': 'dé pé há',
    'DUZP': 'den uskutečnění zdanitelného plnění',
    'ERP': 'é er pé',
}

NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'p14': 'http://schemas.microsoft.com/office/powerpoint/2010/main',
    'rel': 'http://schemas.openxmlformats.org/package/2006/relationships',
}
R_ID = f'{{{NS["r"]}}}id'
R_EMBED = f'{{{NS["r"]}}}embed'
TYP_NOTES = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide'

PS_TTS = r'''
param($seznam, $hlas)
Add-Type -AssemblyName System.Speech
foreach ($radek in [IO.File]::ReadAllLines($seznam, [Text.Encoding]::UTF8)) {
    if (-not $radek.Trim()) { continue }
    $soubor, $text = $radek.Split("`t", 2)
    $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
    $s.SelectVoice($hlas)
    $s.SetOutputToWaveFile($soubor)
    $s.Speak($text)
    $s.Dispose()
}
'''


def nacti_vyslovnost(soubor):
    slovnik = dict(VYSLOVNOST)
    if soubor:
        with open(soubor, encoding='utf-8-sig') as f:
            for radek in f:
                if '=' in radek and not radek.lstrip().startswith('#'):
                    zkratka, vyslov = radek.split('=', 1)
                    slovnik[zkratka.strip()] = vyslov.strip()
    return slovnik


def vyslovnost(text, slovnik):
    for zkratka in sorted(slovnik, key=len, reverse=True):
        text = re.sub(rf'\b{re.escape(zkratka)}\b', slovnik[zkratka], text)
    return text


def vztahy(z, part):
    """Vrátí {rId: (typ, cílový part)} pro part v zipu."""
    adresar, soubor = posixpath.split(part)
    rels = posixpath.join(adresar, '_rels', soubor + '.rels')
    if rels not in z.namelist():
        return {}
    vysledek = {}
    for rel in ET.fromstring(z.read(rels)).findall('rel:Relationship', NS):
        if rel.get('TargetMode') == 'External':
            continue
        cil = posixpath.normpath(posixpath.join(adresar, rel.get('Target')))
        vysledek[rel.get('Id')] = (rel.get('Type'), cil)
    return vysledek


def radky_poznamek(z, part_notes):
    """Řádky textu v poznámkách ke slidu, zalomení <a:br/> uvnitř odstavce dělí řádky."""
    koren = ET.fromstring(z.read(part_notes))
    radky = []
    for sp in koren.iter(f'{{{NS["p"]}}}sp'):
        ph = sp.find('p:nvSpPr/p:nvPr/p:ph', NS)
        if ph is None or ph.get('type') != 'body':
            continue
        for odstavec in sp.iter(f'{{{NS["a"]}}}p'):
            radek = ''
            for prvek in odstavec:
                if prvek.tag == f'{{{NS["a"]}}}br':
                    radky.append(radek)
                    radek = ''
                elif prvek.tag in (f'{{{NS["a"]}}}r', f'{{{NS["a"]}}}fld'):
                    radek += ''.join(t.text or '' for t in prvek.iter(f'{{{NS["a"]}}}t'))
            radky.append(radek)
    return radky


def slidy(z):
    """Vrátí seznam partů slidů v pořadí prezentace."""
    prezentace = 'ppt/presentation.xml'
    rels = vztahy(z, prezentace)
    koren = ET.fromstring(z.read(prezentace))
    return [rels[s.get(R_ID)][1] for s in koren.findall('p:sldIdLst/p:sldId', NS)]


def najdi_audio(z, cisla_slidu):
    """Vrátí seznam (slide, název ikony, text, part nahrávky v zipu)."""
    vysledek = []
    for cislo, part in enumerate(slidy(z), 1):
        if cisla_slidu and cislo not in cisla_slidu:
            continue
        rels = vztahy(z, part)
        ikony = {}
        for pic in ET.fromstring(z.read(part)).iter(f'{{{NS["p"]}}}pic'):
            nazev = pic.find('p:nvPicPr/p:cNvPr', NS).get('name', '')
            media = pic.find('.//p14:media', NS)
            if not nazev.startswith('Audio ') or media is None:
                continue
            ikony[nazev[len('Audio '):]] = rels[media.get(R_EMBED)][1]
        if not ikony:
            continue
        sdilene = [n for n, p in ikony.items() if list(ikony.values()).count(p) > 1]
        if sdilene:
            # PowerPoint při vložení stejného souboru uloží nahrávku jen jednou a ikony ji sdílejí
            sys.exit(f'slide {cislo}: ikony {sdilene} sdílejí jednu nahrávku. Vložte do každé jiný soubor a spusťte skript znovu.')
        jine = [p for p in ikony.values() if not p.lower().endswith('.mp3')]
        if jine:
            sys.exit(f'slide {cislo}: nahrávky {jine} nejsou mp3, skript umí vyměnit jen mp3.')
        texty = {}
        notes = [cil for typ, cil in rels.values() if typ == TYP_NOTES]
        for radek in radky_poznamek(z, notes[0]) if notes else []:
            m = re.match(r'^\s*(.+?):\s+(.+)$', radek)
            if m and m.group(1) in ikony:
                texty[m.group(1)] = m.group(2).strip()
        for nazev, media in ikony.items():
            if nazev not in texty:
                print(f'slide {cislo}: ikona {nazev!r} nemá v poznámkách text, nahrávka zůstává beze změny')
                continue
            vysledek.append((cislo, nazev, texty[nazev], media))
    return vysledek


def namluv(texty, adresar, hlas, tempo):
    seznam = os.path.join(adresar, 'seznam.txt')
    with open(seznam, 'w', encoding='utf-8') as f:
        for i, text in enumerate(texty):
            f.write(f'{os.path.join(adresar, f"a{i:02d}.wav")}\t{text}\n')
    skript = os.path.join(adresar, 'tts.ps1')
    with open(skript, 'w', encoding='utf-8-sig') as f:
        f.write(PS_TTS)
    subprocess.run(['pwsh', '-NoProfile', '-File', skript, seznam, hlas], check=True)
    mp3 = []
    for i in range(len(texty)):
        wav = os.path.join(adresar, f'a{i:02d}.wav')
        cil = os.path.join(adresar, f'a{i:02d}.mp3')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-filter:a', f'atempo={tempo}',
                        '-codec:a', 'libmp3lame', '-q:a', '5', cil], check=True)
        mp3.append(cil)
    return mp3


def vymen_media(pptx, nahrady):
    """Přepíše soubor .pptx s vyměněnými částmi ppt/media/*."""
    docasny = pptx + '.novy'
    with zipfile.ZipFile(pptx) as zdroj, zipfile.ZipFile(docasny, 'w', zipfile.ZIP_DEFLATED) as cil:
        for polozka in zdroj.infolist():
            data = zdroj.read(polozka.filename)
            if polozka.filename in nahrady:
                with open(nahrady[polozka.filename], 'rb') as f:
                    data = f.read()
            cil.writestr(polozka, data)
    os.replace(docasny, pptx)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('pptx')
    ap.add_argument('--slide', type=int, action='append', help='číslo slidu, lze opakovat, bez něj všechny')
    ap.add_argument('--vyslovnost', help='slovník výslovnosti, výchozí vyslovnost.txt vedle prezentace, pokud existuje')
    ap.add_argument('--hlas', default=HLAS, help=f'hlas System.Speech, výchozí {HLAS}')
    ap.add_argument('--tempo', type=float, default=TEMPO, help=f'zrychlení přes ffmpeg atempo, výchozí {TEMPO}')
    ap.add_argument('--dry-run', action='store_true', help='jen vypíše, co by namluvil')
    a = ap.parse_args()

    soubor = a.vyslovnost
    vychozi = os.path.join(os.path.dirname(os.path.abspath(a.pptx)), 'vyslovnost.txt')
    if not soubor and os.path.exists(vychozi):
        soubor = vychozi
    slovnik = nacti_vyslovnost(soubor)
    if soubor:
        print(f'slovník výslovnosti: {soubor}')

    with zipfile.ZipFile(a.pptx) as z:
        polozky = najdi_audio(z, a.slide)
    for cislo, nazev, text, media in polozky:
        print(f'slide {cislo} | {nazev} | {media} | {vyslovnost(text, slovnik)}')
    if a.dry_run or not polozky:
        return
    for prikaz in ('pwsh', 'ffmpeg'):
        if not shutil.which(prikaz):
            sys.exit(f'Chybí {prikaz} v PATH.')
    with tempfile.TemporaryDirectory() as adresar:
        mp3 = namluv([vyslovnost(p[2], slovnik) for p in polozky], adresar, a.hlas, a.tempo)
        vymen_media(a.pptx, {p[3]: soubor for p, soubor in zip(polozky, mp3)})
    print(f'Hotovo: vyměněno {len(polozky)} nahrávek v {a.pptx}')


if __name__ == '__main__':
    main()
