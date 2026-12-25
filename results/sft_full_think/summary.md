# sft_full_think

```
{
 "run": "sft_full_think",
 "data": "test",
 "model": "checkpoints/sft_full/merged",
 "mode": "think",
 "greedy": false,
 "n": 1,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 500,
 "seconds": 3638,
 "truncated": 21
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 500 | 383 | 76.6% | 359.25 | 22 |
| resmi 480 (seçmeli hariç) | 480 | 365 | 76.0% | 341.75 | 22 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 125 | 97 | 77.6% | 91.75 | 7 |
| 2024 | 125 | 98 | 78.4% | 92.5 | 5 |
| 2025 | 125 | 96 | 76.8% | 89.75 | 4 |
| 2026 | 125 | 92 | 73.6% | 85.25 | 6 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| fen | 80 | 69 | 86.2% | 66.25 | 0 |
| matematik | 160 | 119 | 74.4% | 113.25 | 18 |
| sosyal | 100 | 85 | 85.0% | 81.25 | 0 |
| turkce | 160 | 110 | 68.8% | 98.5 | 4 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Biyoloji | 24 | 22 | 91.7% | 21.5 | 0 |
| Coğrafya | 20 | 17 | 85.0% | 16.25 | 0 |
| Din Kültürü ve Ahlak Bilgisi | 20 | 18 | 90.0% | 17.5 | 0 |
| Felsefe | 20 | 17 | 85.0% | 16.25 | 0 |
| Felsefe (Din Kültürü yerine seçmeli) | 20 | 18 | 90.0% | 17.5 | 0 |
| Fizik | 28 | 21 | 75.0% | 19.25 | 0 |
| Kimya | 28 | 26 | 92.9% | 25.5 | 0 |
| Tarih | 20 | 15 | 75.0% | 13.75 | 0 |
| Temel Matematik | 160 | 119 | 74.4% | 113.25 | 18 |
| Türkçe | 160 | 110 | 68.8% | 98.5 | 4 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 66 | 43 | 65.1% | 38.0 | 3 |
| image_required | 131 | 92 | 70.2% | 85.75 | 14 |
| text_only | 303 | 248 | 81.8% | 235.5 | 5 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/fen | 20 | 17 | 85.0% | 16.25 | 0 |
| 2023/matematik | 40 | 29 | 72.5% | 27.75 | 6 |
| 2023/sosyal | 20 | 17 | 85.0% | 16.25 | 0 |
| 2023/turkce | 40 | 29 | 72.5% | 26.5 | 1 |
| 2024/fen | 20 | 18 | 90.0% | 17.5 | 0 |
| 2024/matematik | 40 | 34 | 85.0% | 33.5 | 4 |
| 2024/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2024/turkce | 40 | 26 | 65.0% | 22.75 | 1 |
| 2025/fen | 20 | 18 | 90.0% | 17.5 | 0 |
| 2025/matematik | 40 | 30 | 75.0% | 28.25 | 3 |
| 2025/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2025/turkce | 40 | 28 | 70.0% | 25.25 | 1 |
| 2026/fen | 20 | 16 | 80.0% | 15.0 | 0 |
| 2026/matematik | 40 | 26 | 65.0% | 23.75 | 5 |
| 2026/sosyal | 20 | 18 | 90.0% | 17.5 | 0 |
| 2026/turkce | 40 | 27 | 67.5% | 24.0 | 1 |
