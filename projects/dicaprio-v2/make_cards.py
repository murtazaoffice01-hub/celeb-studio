"""Photo cards for the DiCaprio video: stills grabbed from the source clips at their native resolution.

    python projects/dicaprio-v2/make_cards.py [name ...]

Each card = (source clip in assets/v2/, time in s, crop as fractions x0 y0 x1 y1).
No rescaling: the renderer sizes the print from the real pixels, so a still from a
360p clip stays a small print instead of being blown up to full screen.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = HERE / "assets" / "v2"
OUT = HERE / "assets" / "cards"

CARDS = {
    # Gisele (ET archive 1080p; VH1 2004 480p; Oscars 2005 480p)
    "gis":          ("XU9omFwiLTw", 12.0, (0.2, 0.0, 1.0, 0.76)),
    "gis2":         ("XU9omFwiLTw", 20.5, (0.2, 0.0, 1.0, 0.76)),
    "gis3":         ("XU9omFwiLTw", 44.5, (0.2, 0.0, 1.0, 0.76)),
    "gis_2000":     ("XU9omFwiLTw", 5.0, (0.15, 0.12, 0.8, 0.76)),
    "gis_runway":   ("aEvHml1mJHw", 1.0, (0.13, 0.0, 0.8, 0.82)),
    "gis_vh1":      ("aEvHml1mJHw", 337.0, (0.13, 0.0, 0.8, 0.82)),
    "gis_int":      ("aEvHml1mJHw", 1176.0, (0.13, 0.0, 0.8, 0.82)),
    "gis_osc05b":   ("2nrHaQdvE1w", 101.0, (0.16, 0.15, 0.86, 0.87)),
    "gis_osc_60m":  ("tYOdfQJd_P4", 452.0, (0.17, 0.0, 0.9, 0.86)),
    # Bar (FashionTV Cannes 2011 1080p; Conan 2012 1080p; paparazzi 2007 360p)
    "bar":          ("65j8qTXvPwM", 37.0, (0.22, 0.12, 0.86, 0.9)),
    "bar_conan":    ("8nYH7AFXNRE", 42.0, (0.12, 0.0, 0.88, 1.0)),
    "bar_leo":      ("bD69G2SKEnA", 7.5, (0.13, 0.2, 0.87, 0.78)),
    # Blake (60 Minutes 1080p; PopSugar 2011 360p)
    "blake_60m":    ("tYOdfQJd_P4", 460.0, (0.15, 0.0, 0.92, 0.86)),
    "blake_photo":  ("9USk9ulHHqY", 72.0, (0.33, 0.06, 0.86, 0.9)),
    "blake_night":  ("9USk9ulHHqY", 98.5, (0.02, 0.06, 0.86, 0.9)),
    # Leo
    "leo_60m":      ("tYOdfQJd_P4", 30.0, (0.15, 0.0, 1.0, 0.86)),
    "leo_cannes":   ("tYOdfQJd_P4", 440.0, (0.15, 0.0, 0.92, 0.86)),
    "leo_22":       ("FTydN1FnkEg", 30.0, (0.14, 0.02, 0.86, 1.0)),
    "leo_titanic":  ("7xnU4e0tkA0", 40.0, (0.12, 0.15, 0.86, 1.0)),
    "leo_obaa":     ("em-GZFZhI04", 1.0, (0.0, 0.1, 0.85, 1.0)),
    "leo_gg":       ("jqLh6u2WJX0", 42.0, (0.0, 0.0, 0.95, 0.88)),
    "leo_2022":     ("Ge9vtci04aI", 21.0, (0.0, 0.0, 0.8, 0.85)),
    "osc26_leo":    ("Uz41CaFZciY", 16.0, (0.0, 0.0, 1.0, 1.0)),
    # Erin (Hawaii 2012 1080p)
    "erin":         ("DwUAE4Pml4w", 12.0, (0.04, 0.0, 0.5, 0.42)),
    "erin_leo":     ("DwUAE4Pml4w", 31.0, (0.25, 0.0, 0.85, 0.9)),
    # Toni (BILD 1080p; 720p)
    "toni_cannes":  ("8K9smkJqdhI", 24.0, (0.33, 0.0, 0.95, 1.0)),
    "toni_face":    ("8K9smkJqdhI", 18.5, (0.15, 0.05, 0.75, 1.0)),   # thumbnail
    "toni_leo":     ("8K9smkJqdhI", 48.0, (0.1, 0.05, 0.95, 1.0)),
    "toni_port":    ("e6I_rJYCIWM", 108.0, (0.12, 0.0, 1.0, 0.82)),
    "toni_runway":  ("e6I_rJYCIWM", 126.0, (0.12, 0.15, 1.0, 0.82)),
    # Kelly (720p)
    "kelly":        ("epPG8WppP6Y", 10.0, (0.5, 0.03, 0.88, 0.6)),
    "kelly_leo":    ("epPG8WppP6Y", 10.0, (0.12, 0.03, 0.88, 0.78)),
    # Nina (ET 720p; paparazzi 480p)
    "nina":         ("rgFiXNgpGbg", 57.0, (0.53, 0.0, 1.0, 0.85)),
    "nina_leo":     ("rgFiXNgpGbg", 6.0, (0.17, 0.0, 1.0, 0.85)),
    "nina_carpet":  ("rgFiXNgpGbg", 13.0, (0.17, 0.0, 0.85, 0.85)),
    "nina_si":      ("rgFiXNgpGbg", 65.0, (0.15, 0.0, 0.9, 0.85)),
    "nina_leo2":    ("yFR3qZK4-kM", 1.0, (0.13, 0.02, 0.75, 0.98)),
    "nina_walk":    ("yFR3qZK4-kM", 16.0, (0.2, 0.02, 0.75, 0.98)),
    # Camila (1080p, Cannes 720p)
    "cam":          ("QUoJKV3HbUg", 85.0, (0.14, 0.0, 1.0, 0.85)),
    "cam_lacma":    ("QUoJKV3HbUg", 85.0, (0.14, 0.0, 1.0, 0.85)),
    "cam_leo_event": ("QUoJKV3HbUg", 133.0, (0.14, 0.0, 1.0, 0.85)),
    "cam_osc":      ("w839cD4l3GA", 26.0, (0.39, 0.02, 0.775, 0.66)),
    "cam_ig":       ("khALLbGjOT0", 9.0, (0.31, 0.0, 0.69, 0.85)),
    "cam_carpet":   ("Ge9vtci04aI", 56.0, (0.0, 0.0, 0.8, 0.85)),
    "cam_cannes":   ("OqDD8sXKjl0", 13.0, (0.25, 0.0, 0.75, 0.62)),
    "cam_leo_osc":  ("jqLh6u2WJX0", 61.0, (0.02, 0.0, 0.66, 0.88)),
    "cam_leo_walk": ("jqLh6u2WJX0", 65.0, (0.33, 0.0, 0.66, 0.95)),
    "cam_leo_psg":  ("jqLh6u2WJX0", 72.5, (0.0, 0.0, 0.95, 0.88)),
    "cam_leo_shop": ("NLai5jTnsis", 33.0, (0.0, 0.12, 0.8, 1.0)),
    # Gigi (E! 1080p)
    "gigi":         ("Ge9vtci04aI", 29.0, (0.0, 0.0, 0.8, 0.85)),
    "gigi2":        ("Ge9vtci04aI", 36.0, (0.2, 0.0, 0.8, 0.85)),
    "gigi_met":     ("Ge9vtci04aI", 11.0, (0.0, 0.0, 0.8, 0.85)),
    "gigi_vma":     ("Ge9vtci04aI", 71.0, (0.0, 0.0, 0.8, 0.85)),
    # Vittoria (Vogue France 1440p; walk 1440p; shop 1080p)
    "vit":          ("9QjuhE2epio", 140.0, (0.1, 0.0, 0.9, 0.8)),
    "vit2":         ("9QjuhE2epio", 300.0, (0.1, 0.0, 0.9, 0.8)),
    "vit_cafe":     ("9QjuhE2epio", 56.0, (0.1, 0.0, 0.9, 0.8)),
    "vit_walk":     ("sTbLJUdjwe0", 5.0, (0.12, 0.12, 0.74, 1.0)),
    "vit_shop2":    ("qbalYkPDxOo", 9.5, (0.5, 0.0, 1.0, 0.8)),
}


def grab(name: str) -> None:
    vid, t, (x0, y0, x1, y1) = CARDS[name]
    vf = f"crop=trunc(iw*{x1 - x0}/2)*2:trunc(ih*{y1 - y0}/2)*2:iw*{x0}:ih*{y0}"
    out = OUT / f"{name}.jpg"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(V / f"{vid}.mp4"),
                    "-frames:v", "1", "-vf", vf, "-q:v", "1", str(out)], check=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[1:] or CARDS:
        grab(n)
        print(n)
