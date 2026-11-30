import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.ocr import normalize, evaluate, extract

def test_normalization():
    assert normalize(" MF - 2026 ") == "mf 2026"
    assert normalize("شركة  النور") == "شركة النور"

def test_evaluation_perfect():
    row = {"file":"one.png","language":"ar","company_name":"شركة النور","tax_id":"MF-1","address":"الرباط"}
    result = evaluate([row], [row])
    assert result["field_accuracy"] == 1.0
    assert result["total_fields"] == 3

def test_extract_real_sample():
    p = Path(__file__).resolve().parents[1] / "data/samples/fiche_fr.png"
    if p.exists():
        result = extract(p, "fr")
        assert result["company_name"]
        assert result["tax_id"]
        assert result["address"]
