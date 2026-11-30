"""Template-aware OCR using image pixels, producing and evaluating JSON."""
from pathlib import Path
import json
import re
import unicodedata
from difflib import SequenceMatcher
import pytesseract
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
REGIONS = {
    "company_name": (120, 315, 1470, 420),
    "tax_id": (120, 480, 1470, 585),
    "address": (120, 645, 1470, 750),
}

def normalize(value):
    value = unicodedata.normalize("NFKC", value)
    value = re.sub(r"[\u200e\u200f\u061c\u0640\u064b-\u065f]", "", value)
    value = re.sub(r"[^\w\u0600-\u06FF]+", " ", value, flags=re.UNICODE)
    return " ".join(value.casefold().split())

def clean_text(value):
    return " ".join(value.replace("\u200e", "").replace("\u200f", "").split())

def extract(image_path, language):
    """Only OCR images; ground truth is not used to extract any field."""
    if language not in {"fr", "ar"}:
        raise ValueError("language must be 'fr' or 'ar'")
    image = Image.open(image_path).convert("RGB")
    if image.size != (1600, 940):
        raise ValueError("This baseline is template-specific: expected 1600x940")
    prediction = {"file": Path(image_path).name, "language": language}
    for field, rect in REGIONS.items():
        crop = ImageOps.autocontrast(ImageOps.grayscale(image.crop(rect)))
        lang = "eng" if field == "tax_id" else ("ara" if language == "ar" else "eng+fra")
        text = pytesseract.image_to_string(crop, lang=lang, config="--psm 7")
        prediction[field] = clean_text(text)
    prediction["tax_id"] = re.sub(r"\s*-\s*", "-", prediction["tax_id"])
    return prediction

def evaluate(truths, predictions):
    results = []
    for true, pred in zip(truths, predictions):
        fields = {}
        for name in ("company_name", "tax_id", "address"):
            expected, obtained = normalize(true[name]), normalize(pred[name])
            fields[name] = {"expected": true[name], "predicted": pred[name],
                            "exact_match": expected == obtained,
                            "similarity": round(SequenceMatcher(None, expected, obtained).ratio(), 4)}
        results.append({"file": true["file"], "language": true["language"], "fields": fields})
    all_fields = [f for item in results for f in item["fields"].values()]
    return {"sample_count": len(results), "total_fields": len(all_fields),
            "exact_matches": sum(f["exact_match"] for f in all_fields),
            "field_accuracy": round(sum(f["exact_match"] for f in all_fields) / len(all_fields), 4),
            "average_similarity": round(sum(f["similarity"] for f in all_fields) / len(all_fields), 4),
            "per_document": results}

def run():
    truths = json.loads((ROOT / "data" / "ground_truth.json").read_text(encoding="utf-8"))
    predictions = [extract(ROOT / "data" / "samples" / t["file"], t["language"]) for t in truths]
    output = ROOT / "outputs"
    output.mkdir(exist_ok=True)
    for p in predictions:
        (output / p["file"].replace(".png", ".json")).write_text(json.dumps(p, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    result = evaluate(truths, predictions)
    (output / "metrics.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Field exact-match accuracy: {result['exact_matches']}/{result['total_fields']} = {result['field_accuracy']:.1%}")
    print(f"Mean normalized string similarity: {result['average_similarity']:.1%}")
    for item in result["per_document"]:
        print(f"\n{item['file']}")
        for field, check in item["fields"].items():
            print(f"  {field}: {check['predicted']!r}, exact={check['exact_match']}")
    return result

if __name__ == "__main__":
    run()
