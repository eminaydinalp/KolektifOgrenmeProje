# base_think

```
{
 "run": "base_think",
 "data": "test",
 "model": "Qwen/Qwen3.5-4B",
 "mode": "think",
 "greedy": false,
 "n": 1,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 500,
 "seconds": 3654,
 "truncated": 14
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 500 | 390 | 78.0% | 366.25 | 15 |
| resmi 480 (seçmeli hariç) | 480 | 371 | 77.3% | 347.5 | 15 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 125 | 95 | 76.0% | 88.5 | 4 |
| 2024 | 125 | 101 | 80.8% | 95.25 | 1 |
| 2025 | 125 | 97 | 77.6% | 91.75 | 7 |
| 2026 | 125 | 97 | 77.6% | 90.75 | 3 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| fen | 80 | 70 | 87.5% | 67.75 | 1 |
| matematik | 160 | 119 | 74.4% | 111.5 | 11 |
| sosyal | 100 | 86 | 86.0% | 82.5 | 0 |
| turkce | 160 | 115 | 71.9% | 104.5 | 3 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Biyoloji | 24 | 24 | 100.0% | 24.0 | 0 |
| Coğrafya | 20 | 13 | 65.0% | 11.25 | 0 |
| Din Kültürü ve Ahlak Bilgisi | 20 | 19 | 95.0% | 18.75 | 0 |
| Felsefe | 20 | 18 | 90.0% | 17.5 | 0 |
| Felsefe (Din Kültürü yerine seçmeli) | 20 | 19 | 95.0% | 18.75 | 0 |
| Fizik | 28 | 20 | 71.4% | 18.0 | 0 |
| Kimya | 28 | 26 | 92.9% | 25.75 | 1 |
| Tarih | 20 | 17 | 85.0% | 16.25 | 0 |
| Temel Matematik | 160 | 119 | 74.4% | 111.5 | 11 |
| Türkçe | 160 | 115 | 71.9% | 104.5 | 3 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 66 | 50 | 75.8% | 47.0 | 4 |
| image_required | 131 | 86 | 65.6% | 76.75 | 8 |
| text_only | 303 | 254 | 83.8% | 242.5 | 3 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/fen | 20 | 16 | 80.0% | 15.25 | 1 |
| 2023/matematik | 40 | 32 | 80.0% | 30.25 | 1 |
| 2023/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2023/turkce | 40 | 26 | 65.0% | 23.0 | 2 |
| 2024/fen | 20 | 17 | 85.0% | 16.25 | 0 |
| 2024/matematik | 40 | 31 | 77.5% | 29.0 | 1 |
| 2024/sosyal | 20 | 19 | 95.0% | 18.75 | 0 |
| 2024/turkce | 40 | 30 | 75.0% | 27.5 | 0 |
| 2025/fen | 20 | 19 | 95.0% | 18.75 | 0 |
| 2025/matematik | 40 | 27 | 67.5% | 25.25 | 6 |
| 2025/sosyal | 20 | 15 | 75.0% | 13.75 | 0 |
| 2025/turkce | 40 | 31 | 77.5% | 29.0 | 1 |
| 2026/fen | 20 | 18 | 90.0% | 17.5 | 0 |
| 2026/matematik | 40 | 29 | 72.5% | 27.0 | 3 |
| 2026/sosyal | 20 | 17 | 85.0% | 16.25 | 0 |
| 2026/turkce | 40 | 28 | 70.0% | 25.0 | 0 |
