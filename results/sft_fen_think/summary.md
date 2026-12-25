# sft_fen_think

```
{
 "run": "sft_fen_think",
 "data": "test",
 "model": "checkpoints/sft_fen/merged",
 "mode": "think",
 "greedy": false,
 "n": 1,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 500,
 "seconds": 3194,
 "truncated": 16
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 500 | 382 | 76.4% | 357.0 | 18 |
| resmi 480 (seçmeli hariç) | 480 | 363 | 75.6% | 338.25 | 18 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 125 | 96 | 76.8% | 88.75 | 0 |
| 2024 | 125 | 94 | 75.2% | 87.25 | 4 |
| 2025 | 125 | 95 | 76.0% | 89.5 | 8 |
| 2026 | 125 | 97 | 77.6% | 91.5 | 6 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| fen | 80 | 68 | 85.0% | 65.5 | 2 |
| matematik | 160 | 123 | 76.9% | 116.25 | 10 |
| sosyal | 100 | 83 | 83.0% | 79.0 | 1 |
| turkce | 160 | 108 | 67.5% | 96.25 | 5 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Biyoloji | 24 | 21 | 87.5% | 20.25 | 0 |
| Coğrafya | 20 | 13 | 65.0% | 11.25 | 0 |
| Din Kültürü ve Ahlak Bilgisi | 20 | 15 | 75.0% | 14.0 | 1 |
| Felsefe | 20 | 19 | 95.0% | 18.75 | 0 |
| Felsefe (Din Kültürü yerine seçmeli) | 20 | 19 | 95.0% | 18.75 | 0 |
| Fizik | 28 | 20 | 71.4% | 18.5 | 2 |
| Kimya | 28 | 27 | 96.4% | 26.75 | 0 |
| Tarih | 20 | 17 | 85.0% | 16.25 | 0 |
| Temel Matematik | 160 | 123 | 76.9% | 116.25 | 10 |
| Türkçe | 160 | 108 | 67.5% | 96.25 | 5 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 66 | 47 | 71.2% | 43.0 | 3 |
| image_required | 131 | 90 | 68.7% | 81.75 | 8 |
| text_only | 303 | 245 | 80.9% | 232.25 | 7 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/fen | 20 | 16 | 80.0% | 15.0 | 0 |
| 2023/matematik | 40 | 34 | 85.0% | 32.5 | 0 |
| 2023/sosyal | 20 | 15 | 75.0% | 13.75 | 0 |
| 2023/turkce | 40 | 26 | 65.0% | 22.5 | 0 |
| 2024/fen | 20 | 18 | 90.0% | 17.75 | 1 |
| 2024/matematik | 40 | 33 | 82.5% | 31.5 | 1 |
| 2024/sosyal | 20 | 14 | 70.0% | 12.75 | 1 |
| 2024/turkce | 40 | 25 | 62.5% | 21.5 | 1 |
| 2025/fen | 20 | 19 | 95.0% | 18.75 | 0 |
| 2025/matematik | 40 | 27 | 67.5% | 25.25 | 6 |
| 2025/sosyal | 20 | 17 | 85.0% | 16.25 | 0 |
| 2025/turkce | 40 | 27 | 67.5% | 24.25 | 2 |
| 2026/fen | 20 | 15 | 75.0% | 14.0 | 1 |
| 2026/matematik | 40 | 29 | 72.5% | 27.0 | 3 |
| 2026/sosyal | 20 | 18 | 90.0% | 17.5 | 0 |
| 2026/turkce | 40 | 30 | 75.0% | 28.0 | 2 |
