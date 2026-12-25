# sft_matematik_think

```
{
 "run": "sft_matematik_think",
 "data": "test",
 "model": "checkpoints/sft_matematik/merged",
 "mode": "think",
 "greedy": false,
 "n": 1,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 500,
 "seconds": 2905,
 "truncated": 11
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 500 | 385 | 77.0% | 359.25 | 12 |
| resmi 480 (seçmeli hariç) | 480 | 370 | 77.1% | 345.5 | 12 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 125 | 102 | 81.6% | 96.25 | 0 |
| 2024 | 125 | 93 | 74.4% | 86.0 | 4 |
| 2025 | 125 | 100 | 80.0% | 94.75 | 4 |
| 2026 | 125 | 90 | 72.0% | 82.25 | 4 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| fen | 80 | 69 | 86.2% | 66.5 | 1 |
| matematik | 160 | 128 | 80.0% | 122.5 | 10 |
| sosyal | 100 | 79 | 79.0% | 73.75 | 0 |
| turkce | 160 | 109 | 68.1% | 96.5 | 1 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Biyoloji | 24 | 23 | 95.8% | 22.75 | 0 |
| Coğrafya | 20 | 15 | 75.0% | 13.75 | 0 |
| Din Kültürü ve Ahlak Bilgisi | 20 | 17 | 85.0% | 16.25 | 0 |
| Felsefe | 20 | 19 | 95.0% | 18.75 | 0 |
| Felsefe (Din Kültürü yerine seçmeli) | 20 | 15 | 75.0% | 13.75 | 0 |
| Fizik | 28 | 20 | 71.4% | 18.25 | 1 |
| Kimya | 28 | 26 | 92.9% | 25.5 | 0 |
| Tarih | 20 | 13 | 65.0% | 11.25 | 0 |
| Temel Matematik | 160 | 128 | 80.0% | 122.5 | 10 |
| Türkçe | 160 | 109 | 68.1% | 96.5 | 1 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 66 | 51 | 77.3% | 47.25 | 0 |
| image_required | 131 | 94 | 71.8% | 87.5 | 11 |
| text_only | 303 | 240 | 79.2% | 224.5 | 1 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/fen | 20 | 16 | 80.0% | 15.0 | 0 |
| 2023/matematik | 40 | 37 | 92.5% | 36.25 | 0 |
| 2023/sosyal | 20 | 15 | 75.0% | 13.75 | 0 |
| 2023/turkce | 40 | 30 | 75.0% | 27.5 | 0 |
| 2024/fen | 20 | 18 | 90.0% | 17.75 | 1 |
| 2024/matematik | 40 | 33 | 82.5% | 31.75 | 2 |
| 2024/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2024/turkce | 40 | 23 | 57.5% | 19.0 | 1 |
| 2025/fen | 20 | 18 | 90.0% | 17.5 | 0 |
| 2025/matematik | 40 | 31 | 77.5% | 29.75 | 4 |
| 2025/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2025/turkce | 40 | 31 | 77.5% | 28.75 | 0 |
| 2026/fen | 20 | 17 | 85.0% | 16.25 | 0 |
| 2026/matematik | 40 | 27 | 67.5% | 24.75 | 4 |
| 2026/sosyal | 20 | 17 | 85.0% | 16.25 | 0 |
| 2026/turkce | 40 | 25 | 62.5% | 21.25 | 0 |
