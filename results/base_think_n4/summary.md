# base_think_n4

```
{
 "run": "base_think_n4",
 "data": "test",
 "model": "Qwen/Qwen3.5-4B",
 "mode": "think",
 "greedy": false,
 "n": 4,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 500,
 "seconds": 13537,
 "truncated": 64
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 500 | 399 | 79.8% | 374.25 | 2 |
| resmi 480 (seçmeli hariç) | 480 | 381 | 79.4% | 356.75 | 2 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 125 | 96 | 76.8% | 89.0 | 1 |
| 2024 | 125 | 97 | 77.6% | 90.0 | 0 |
| 2025 | 125 | 102 | 81.6% | 96.25 | 0 |
| 2026 | 125 | 104 | 83.2% | 99.0 | 1 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| fen | 80 | 73 | 91.2% | 71.25 | 0 |
| matematik | 160 | 136 | 85.0% | 130.0 | 0 |
| sosyal | 100 | 82 | 82.0% | 77.5 | 0 |
| turkce | 160 | 108 | 67.5% | 95.5 | 2 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Biyoloji | 24 | 23 | 95.8% | 22.75 | 0 |
| Coğrafya | 20 | 12 | 60.0% | 10.0 | 0 |
| Din Kültürü ve Ahlak Bilgisi | 20 | 18 | 90.0% | 17.5 | 0 |
| Felsefe | 20 | 17 | 85.0% | 16.25 | 0 |
| Felsefe (Din Kültürü yerine seçmeli) | 20 | 18 | 90.0% | 17.5 | 0 |
| Fizik | 28 | 24 | 85.7% | 23.0 | 0 |
| Kimya | 28 | 26 | 92.9% | 25.5 | 0 |
| Tarih | 20 | 17 | 85.0% | 16.25 | 0 |
| Temel Matematik | 160 | 136 | 85.0% | 130.0 | 0 |
| Türkçe | 160 | 108 | 67.5% | 95.5 | 2 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 66 | 49 | 74.2% | 45.0 | 1 |
| image_required | 131 | 100 | 76.3% | 92.25 | 0 |
| text_only | 303 | 250 | 82.5% | 237.0 | 1 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/fen | 20 | 16 | 80.0% | 15.0 | 0 |
| 2023/matematik | 40 | 35 | 87.5% | 33.75 | 0 |
| 2023/sosyal | 20 | 17 | 85.0% | 16.25 | 0 |
| 2023/turkce | 40 | 24 | 60.0% | 20.25 | 1 |
| 2024/fen | 20 | 20 | 100.0% | 20.0 | 0 |
| 2024/matematik | 40 | 33 | 82.5% | 31.25 | 0 |
| 2024/sosyal | 20 | 14 | 70.0% | 12.5 | 0 |
| 2024/turkce | 40 | 26 | 65.0% | 22.5 | 0 |
| 2025/fen | 20 | 20 | 100.0% | 20.0 | 0 |
| 2025/matematik | 40 | 34 | 85.0% | 32.5 | 0 |
| 2025/sosyal | 20 | 15 | 75.0% | 13.75 | 0 |
| 2025/turkce | 40 | 28 | 70.0% | 25.0 | 0 |
| 2026/fen | 20 | 17 | 85.0% | 16.25 | 0 |
| 2026/matematik | 40 | 34 | 85.0% | 32.5 | 0 |
| 2026/sosyal | 20 | 18 | 90.0% | 17.5 | 0 |
| 2026/turkce | 40 | 30 | 75.0% | 27.75 | 1 |
