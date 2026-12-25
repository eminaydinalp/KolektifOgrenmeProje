# sft_sosyal_think

```
{
 "run": "sft_sosyal_think",
 "data": "test",
 "model": "checkpoints/sft_sosyal/merged",
 "mode": "think",
 "greedy": false,
 "n": 1,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 500,
 "seconds": 2935,
 "truncated": 6
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 500 | 382 | 76.4% | 355.0 | 10 |
| resmi 480 (seçmeli hariç) | 480 | 367 | 76.5% | 341.0 | 9 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 125 | 94 | 75.2% | 87.0 | 3 |
| 2024 | 125 | 97 | 77.6% | 90.0 | 0 |
| 2025 | 125 | 95 | 76.0% | 88.5 | 4 |
| 2026 | 125 | 96 | 76.8% | 89.5 | 3 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| fen | 80 | 70 | 87.5% | 67.5 | 0 |
| matematik | 160 | 122 | 76.2% | 114.25 | 7 |
| sosyal | 100 | 81 | 81.0% | 76.5 | 1 |
| turkce | 160 | 109 | 68.1% | 96.75 | 2 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Biyoloji | 24 | 22 | 91.7% | 21.5 | 0 |
| Coğrafya | 20 | 14 | 70.0% | 12.5 | 0 |
| Din Kültürü ve Ahlak Bilgisi | 20 | 16 | 80.0% | 15.0 | 0 |
| Felsefe | 20 | 18 | 90.0% | 17.5 | 0 |
| Felsefe (Din Kültürü yerine seçmeli) | 20 | 15 | 75.0% | 14.0 | 1 |
| Fizik | 28 | 22 | 78.6% | 20.5 | 0 |
| Kimya | 28 | 26 | 92.9% | 25.5 | 0 |
| Tarih | 20 | 18 | 90.0% | 17.5 | 0 |
| Temel Matematik | 160 | 122 | 76.2% | 114.25 | 7 |
| Türkçe | 160 | 109 | 68.1% | 96.75 | 2 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 66 | 44 | 66.7% | 38.75 | 1 |
| image_required | 131 | 91 | 69.5% | 82.5 | 6 |
| text_only | 303 | 247 | 81.5% | 233.75 | 3 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/fen | 20 | 15 | 75.0% | 13.75 | 0 |
| 2023/matematik | 40 | 33 | 82.5% | 31.5 | 1 |
| 2023/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2023/turkce | 40 | 27 | 67.5% | 24.0 | 1 |
| 2024/fen | 20 | 19 | 95.0% | 18.75 | 0 |
| 2024/matematik | 40 | 31 | 77.5% | 28.75 | 0 |
| 2024/sosyal | 20 | 17 | 85.0% | 16.25 | 0 |
| 2024/turkce | 40 | 26 | 65.0% | 22.5 | 0 |
| 2025/fen | 20 | 20 | 100.0% | 20.0 | 0 |
| 2025/matematik | 40 | 26 | 65.0% | 23.25 | 3 |
| 2025/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2025/turkce | 40 | 29 | 72.5% | 26.5 | 1 |
| 2026/fen | 20 | 16 | 80.0% | 15.0 | 0 |
| 2026/matematik | 40 | 32 | 80.0% | 30.75 | 3 |
| 2026/sosyal | 20 | 17 | 85.0% | 16.25 | 0 |
| 2026/turkce | 40 | 27 | 67.5% | 23.75 | 0 |
