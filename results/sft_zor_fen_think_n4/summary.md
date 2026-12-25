# sft_zor_fen_think_n4

```
{
 "run": "sft_zor_fen_think_n4",
 "data": "test",
 "model": "checkpoints/sft_zor_fen/merged",
 "mode": "think",
 "greedy": false,
 "n": 4,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 80,
 "seconds": 1299,
 "truncated": 2
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 80 | 71 | 88.8% | 68.75 | 0 |
| resmi 80 (seçmeli hariç) | 80 | 71 | 88.8% | 68.75 | 0 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 20 | 17 | 85.0% | 16.25 | 0 |
| 2024 | 20 | 18 | 90.0% | 17.5 | 0 |
| 2025 | 20 | 20 | 100.0% | 20.0 | 0 |
| 2026 | 20 | 16 | 80.0% | 15.0 | 0 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| fen | 80 | 71 | 88.8% | 68.75 | 0 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Biyoloji | 24 | 24 | 100.0% | 24.0 | 0 |
| Fizik | 28 | 20 | 71.4% | 18.0 | 0 |
| Kimya | 28 | 27 | 96.4% | 26.75 | 0 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 9 | 8 | 88.9% | 7.75 | 0 |
| image_required | 32 | 26 | 81.2% | 24.5 | 0 |
| text_only | 39 | 37 | 94.9% | 36.5 | 0 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/fen | 20 | 17 | 85.0% | 16.25 | 0 |
| 2024/fen | 20 | 18 | 90.0% | 17.5 | 0 |
| 2025/fen | 20 | 20 | 100.0% | 20.0 | 0 |
| 2026/fen | 20 | 16 | 80.0% | 15.0 | 0 |
