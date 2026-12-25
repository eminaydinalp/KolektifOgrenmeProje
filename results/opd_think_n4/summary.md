# opd_think_n4

```
{
 "run": "opd_think_n4",
 "data": "test",
 "model": "checkpoints/opd/merged",
 "mode": "think",
 "greedy": false,
 "n": 4,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 500,
 "seconds": 11618,
 "truncated": 35
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 500 | 430 | 86.0% | 412.5 | 0 |
| resmi 480 (seçmeli hariç) | 480 | 411 | 85.6% | 393.75 | 0 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 125 | 108 | 86.4% | 103.75 | 0 |
| 2024 | 125 | 107 | 85.6% | 102.5 | 0 |
| 2025 | 125 | 109 | 87.2% | 105.0 | 0 |
| 2026 | 125 | 106 | 84.8% | 101.25 | 0 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| fen | 80 | 74 | 92.5% | 72.5 | 0 |
| matematik | 160 | 139 | 86.9% | 133.75 | 0 |
| sosyal | 100 | 91 | 91.0% | 88.75 | 0 |
| turkce | 160 | 126 | 78.8% | 117.5 | 0 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Biyoloji | 24 | 24 | 100.0% | 24.0 | 0 |
| Coğrafya | 20 | 16 | 80.0% | 15.0 | 0 |
| Din Kültürü ve Ahlak Bilgisi | 20 | 20 | 100.0% | 20.0 | 0 |
| Felsefe | 20 | 19 | 95.0% | 18.75 | 0 |
| Felsefe (Din Kültürü yerine seçmeli) | 20 | 19 | 95.0% | 18.75 | 0 |
| Fizik | 28 | 23 | 82.1% | 21.75 | 0 |
| Kimya | 28 | 27 | 96.4% | 26.75 | 0 |
| Tarih | 20 | 17 | 85.0% | 16.25 | 0 |
| Temel Matematik | 160 | 139 | 86.9% | 133.75 | 0 |
| Türkçe | 160 | 126 | 78.8% | 117.5 | 0 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 66 | 52 | 78.8% | 48.5 | 0 |
| image_required | 131 | 105 | 80.2% | 98.5 | 0 |
| text_only | 303 | 273 | 90.1% | 265.5 | 0 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/fen | 20 | 17 | 85.0% | 16.25 | 0 |
| 2023/matematik | 40 | 37 | 92.5% | 36.25 | 0 |
| 2023/sosyal | 20 | 17 | 85.0% | 16.25 | 0 |
| 2023/turkce | 40 | 32 | 80.0% | 30.0 | 0 |
| 2024/fen | 20 | 19 | 95.0% | 18.75 | 0 |
| 2024/matematik | 40 | 36 | 90.0% | 35.0 | 0 |
| 2024/sosyal | 20 | 17 | 85.0% | 16.25 | 0 |
| 2024/turkce | 40 | 31 | 77.5% | 28.75 | 0 |
| 2025/fen | 20 | 20 | 100.0% | 20.0 | 0 |
| 2025/matematik | 40 | 32 | 80.0% | 30.0 | 0 |
| 2025/sosyal | 20 | 19 | 95.0% | 18.75 | 0 |
| 2025/turkce | 40 | 33 | 82.5% | 31.25 | 0 |
| 2026/fen | 20 | 18 | 90.0% | 17.5 | 0 |
| 2026/matematik | 40 | 34 | 85.0% | 32.5 | 0 |
| 2026/sosyal | 20 | 19 | 95.0% | 18.75 | 0 |
| 2026/turkce | 40 | 30 | 75.0% | 27.5 | 0 |
