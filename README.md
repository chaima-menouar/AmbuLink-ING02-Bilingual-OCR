# AmbuLink ING-02 — Bilingual OCR (French + Arabic)

**PFE 2026–2027 practical test | Chaima Menouar**

This solution creates two entirely synthetic business form images (French and Arabic), extracts company name, tax ID and address from image pixels, exports JSON, and computes field-level precision.

## Reproduce

Requirements: Python 3.10+, Tesseract OCR with language models eng, fra, ara; fonts DejaVu Sans and Noto Sans Arabic.

1. Install Tesseract and its English, French and Arabic language packages, plus DejaVu and Noto Arabic fonts.
2. Install Python packages with: pip install -r requirements.txt
3. Generate examples with: python scripts/generate_samples.py
4. Extract and evaluate with: python -m src.ocr
5. Run tests with: pytest -q

Generated images: data/samples/fiche_fr.png and data/samples/fiche_ar.png; outputs: outputs/fiche_fr.json, outputs/fiche_ar.json, outputs/metrics.json.

## Results

Local test on the two generated samples: **6 of 6 normalized field matches = 100%**, and **three passing tests**. These are clean, template-specific examples, *not* an estimate of real-world accuracy.

The OCR pipeline uses image pixels only for extraction. Ground truth is read solely during evaluation. It uses predefined rectangular regions for the synthetic 1600x940 template, grayscale/autocontrast, and Tesseract language-specific models.

## Limitations

This baseline cannot generalize to different layouts, rotations, scans, handwriting or low-quality images without further detection and validation. See report/evaluation.md.

All details are fictional; no real business data is used.
