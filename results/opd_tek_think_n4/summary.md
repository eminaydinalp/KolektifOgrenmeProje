# opd_tek_think_n4

```
{
 "run": "opd_tek_think_n4",
 "data": "test",
 "model": "checkpoints/opd_tek/merged",
 "mode": "think",
 "greedy": false,
 "n": 4,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 500,
 "seconds": 11698,
 "truncated": 39
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 500 | 427 | 85.4% | 409.25 | 2 |
| resmi 480 (seçmeli hariç) | 480 | 408 | 85.0% | 390.5 | 2 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 125 | 108 | 86.4% | 104.0 | 1 |
| 2024 | 125 | 106 | 84.8% | 101.25 | 0 |
| 2025 | 125 | 107 | 85.6% | 102.75 | 1 |
| 2026 | 125 | 106 | 84.8% | 101.25 | 0 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| fen | 80 | 76 | 95.0% | 75.0 | 0 |
| matematik | 160 | 142 | 88.8% | 138.0 | 2 |
| sosyal | 100 | 88 | 88.0% | 85.0 | 0 |
| turkce | 160 | 121 | 75.6% | 111.25 | 0 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Biyoloji | 24 | 24 | 100.0% | 24.0 | 0 |
| Coğrafya | 20 | 12 | 60.0% | 10.0 | 0 |
| Din Kültürü ve Ahlak Bilgisi | 20 | 19 | 95.0% | 18.75 | 0 |
| Felsefe | 20 | 19 | 95.0% | 18.75 | 0 |
| Felsefe (Din Kültürü yerine seçmeli) | 20 | 19 | 95.0% | 18.75 | 0 |
| Fizik | 28 | 24 | 85.7% | 23.0 | 0 |
| Kimya | 28 | 28 | 100.0% | 28.0 | 0 |
| Tarih | 20 | 19 | 95.0% | 18.75 | 0 |
| Temel Matematik | 160 | 142 | 88.8% | 138.0 | 2 |
| Türkçe | 160 | 121 | 75.6% | 111.25 | 0 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 66 | 54 | 81.8% | 51.0 | 0 |
| image_required | 131 | 104 | 79.4% | 97.75 | 2 |
| text_only | 303 | 269 | 88.8% | 260.5 | 0 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/fen | 20 | 19 | 95.0% | 18.75 | 0 |
| 2023/matematik | 40 | 35 | 87.5% | 34.0 | 1 |
| 2023/sosyal | 20 | 17 | 85.0% | 16.25 | 0 |
| 2023/turkce | 40 | 32 | 80.0% | 30.0 | 0 |
| 2024/fen | 20 | 19 | 95.0% | 18.75 | 0 |
| 2024/matematik | 40 | 36 | 90.0% | 35.0 | 0 |
| 2024/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2024/turkce | 40 | 31 | 77.5% | 28.75 | 0 |
| 2025/fen | 20 | 20 | 100.0% | 20.0 | 0 |
| 2025/matematik | 40 | 34 | 85.0% | 32.75 | 1 |
| 2025/sosyal | 20 | 18 | 90.0% | 17.5 | 0 |
| 2025/turkce | 40 | 30 | 75.0% | 27.5 | 0 |
| 2026/fen | 20 | 18 | 90.0% | 17.5 | 0 |
| 2026/matematik | 40 | 37 | 92.5% | 36.25 | 0 |
| 2026/sosyal | 20 | 18 | 90.0% | 17.5 | 0 |
| 2026/turkce | 40 | 28 | 70.0% | 25.0 | 0 |
