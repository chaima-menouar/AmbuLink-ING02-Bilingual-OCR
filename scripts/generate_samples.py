"""Generate two entirely fictional company forms, one in French and one in Arabic."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "data" / "samples"
FONT_LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_ARABIC = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"

FORMS = [
    {"file":"fiche_fr.png","language":"fr","company_name":"Atlas Medical Services SARL","tax_id":"MF-2026-047193","address":"18 Rue Ibn Sina Casablanca Maroc"},
    {"file":"fiche_ar.png","language":"ar","company_name":"شركة النور للخدمات الطبية","tax_id":"MF-2026-082614","address":"شارع محمد الخامس الرباط المغرب"},
]

def build(form):
    SAMPLES.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (1600, 940), "#eef3f8")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((80, 64, 1520, 875), radius=28, fill="white", outline="#d2dae5", width=3)
    draw.rounded_rectangle((80, 64, 1520, 230), radius=28, fill="#133454")
    draw.rectangle((80, 194, 1520, 230), fill="#133454")
    font = FONT_ARABIC if form["language"] == "ar" else FONT_LATIN
    title_font = ImageFont.truetype(font, 42)
    label_font = ImageFont.truetype(font, 30)
    value_font = ImageFont.truetype(font, 44)
    is_ar = form["language"] == "ar"
    title = "استمارة مؤسسة تجريبية" if is_ar else "FICHE ENTREPRISE — EXEMPLE FICTIF"
    if is_ar:
        draw.text((1420, 115), title, font=title_font, anchor="ra", direction="rtl", fill="white")
    else:
        draw.text((142, 125), title, font=ImageFont.truetype(font, 34), fill="white")
    labels = [("اسم المؤسسة", "Nom de l'entreprise"), ("الرقم الضريبي", "Matricule fiscal"), ("العنوان", "Adresse")]
    positions = [(270, 330), (435, 495), (600, 660)]
    for (ar, fr), (yl, yv), field in zip(labels, positions, ("company_name", "tax_id", "address")):
        draw.line((142, yv + 83, 1452, yv + 83), fill="#dce4ed", width=2)
        if is_ar:
            draw.text((1420, yl), ar, anchor="ra", direction="rtl", font=label_font, fill="#42617c")
            if field == "tax_id":
                draw.text((1420, yv), form[field], anchor="ra", font=ImageFont.truetype(FONT_LATIN, 44), fill="#132b43")
            else:
                draw.text((1420, yv), form[field], anchor="ra", direction="rtl", font=value_font, fill="#132b43")
        else:
            draw.text((142, yl), fr, font=label_font, fill="#42617c")
            draw.text((142, yv), form[field], font=value_font, fill="#132b43")
    draw.text((142, 815), "DEMO / SYNTHETIC — NO REAL COMPANY DATA", font=ImageFont.truetype(FONT_LATIN, 19), fill="#73859a")
    image.save(SAMPLES / form["file"], optimize=True)

if __name__ == "__main__":
    for record in FORMS:
        build(record)
    (ROOT / "data" / "ground_truth.json").write_text(json.dumps(FORMS, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Generated:", ", ".join(f["file"] for f in FORMS))
