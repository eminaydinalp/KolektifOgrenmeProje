# sft_turkce_think

```
{
 "run": "sft_turkce_think",
 "data": "test",
 "model": "checkpoints/sft_turkce/merged",
 "mode": "think",
 "greedy": false,
 "n": 1,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 500,
 "seconds": 3077,
 "truncated": 12
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 500 | 396 | 79.2% | 374.25 | 17 |
| resmi 480 (seçmeli hariç) | 480 | 379 | 79.0% | 358.0 | 17 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 125 | 102 | 81.6% | 97.0 | 3 |
| 2024 | 125 | 92 | 73.6% | 85.25 | 6 |
| 2025 | 125 | 100 | 80.0% | 95.25 | 6 |
| 2026 | 125 | 102 | 81.6% | 96.75 | 2 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| fen | 80 | 70 | 87.5% | 67.5 | 0 |
| matematik | 160 | 130 | 81.2% | 125.75 | 13 |
| sosyal | 100 | 81 | 81.0% | 76.5 | 1 |
| turkce | 160 | 115 | 71.9% | 104.5 | 3 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Biyoloji | 24 | 23 | 95.8% | 22.75 | 0 |
| Coğrafya | 20 | 14 | 70.0% | 12.5 | 0 |
| Din Kültürü ve Ahlak Bilgisi | 20 | 19 | 95.0% | 18.75 | 0 |
| Felsefe | 20 | 16 | 80.0% | 15.0 | 0 |
| Felsefe (Din Kültürü yerine seçmeli) | 20 | 17 | 85.0% | 16.25 | 0 |
| Fizik | 28 | 21 | 75.0% | 19.25 | 0 |
| Kimya | 28 | 26 | 92.9% | 25.5 | 0 |
| Tarih | 20 | 15 | 75.0% | 14.0 | 1 |
| Temel Matematik | 160 | 130 | 81.2% | 125.75 | 13 |
| Türkçe | 160 | 115 | 71.9% | 104.5 | 3 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 66 | 53 | 80.3% | 49.75 | 0 |
| image_required | 131 | 96 | 73.3% | 90.0 | 11 |
| text_only | 303 | 247 | 81.5% | 234.5 | 6 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/fen | 20 | 17 | 85.0% | 16.25 | 0 |
| 2023/matematik | 40 | 37 | 92.5% | 36.75 | 2 |
| 2023/sosyal | 20 | 14 | 70.0% | 12.5 | 0 |
| 2023/turkce | 40 | 29 | 72.5% | 26.5 | 1 |
| 2024/fen | 20 | 17 | 85.0% | 16.25 | 0 |
| 2024/matematik | 40 | 30 | 75.0% | 28.75 | 5 |
| 2024/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2024/turkce | 40 | 26 | 65.0% | 22.75 | 1 |
| 2025/fen | 20 | 19 | 95.0% | 18.75 | 0 |
| 2025/matematik | 40 | 29 | 72.5% | 27.75 | 6 |
| 2025/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2025/turkce | 40 | 31 | 77.5% | 28.75 | 0 |
| 2026/fen | 20 | 17 | 85.0% | 16.25 | 0 |
| 2026/matematik | 40 | 34 | 85.0% | 32.5 | 0 |
| 2026/sosyal | 20 | 18 | 90.0% | 17.75 | 1 |
| 2026/turkce | 40 | 29 | 72.5% | 26.5 | 1 |
