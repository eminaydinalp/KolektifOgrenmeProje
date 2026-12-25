# sft_zor_sosyal_think_n4

```
{
 "run": "sft_zor_sosyal_think_n4",
 "data": "test",
 "model": "checkpoints/sft_zor_sosyal/merged",
 "mode": "think",
 "greedy": false,
 "n": 4,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 100,
 "seconds": 750,
 "truncated": 0
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 100 | 87 | 87.0% | 83.75 | 0 |
| resmi 80 (seçmeli hariç) | 80 | 69 | 86.2% | 66.25 | 0 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 25 | 21 | 84.0% | 20.0 | 0 |
| 2024 | 25 | 20 | 80.0% | 18.75 | 0 |
| 2025 | 25 | 21 | 84.0% | 20.0 | 0 |
| 2026 | 25 | 25 | 100.0% | 25.0 | 0 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| sosyal | 100 | 87 | 87.0% | 83.75 | 0 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Coğrafya | 20 | 13 | 65.0% | 11.25 | 0 |
| Din Kültürü ve Ahlak Bilgisi | 20 | 18 | 90.0% | 17.5 | 0 |
| Felsefe | 20 | 20 | 100.0% | 20.0 | 0 |
| Felsefe (Din Kültürü yerine seçmeli) | 20 | 18 | 90.0% | 17.5 | 0 |
| Tarih | 20 | 18 | 90.0% | 17.5 | 0 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 3 | 2 | 66.7% | 1.75 | 0 |
| image_required | 10 | 5 | 50.0% | 3.75 | 0 |
| text_only | 87 | 80 | 92.0% | 78.25 | 0 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2024/sosyal | 20 | 16 | 80.0% | 15.0 | 0 |
| 2025/sosyal | 20 | 17 | 85.0% | 16.25 | 0 |
| 2026/sosyal | 20 | 20 | 100.0% | 20.0 | 0 |
