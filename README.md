# Vazifalar ilovasi (Flask + SQLite)

Oddiy vazifalar ro'yxati (TODO) web-ilovasi. Vazifalar lokal **SQLite** bazada (`tasks.db`) saqlanadi.

## Imkoniyatlar
- Vazifa qo'shish (nomi, tavsif, muddat)
- Vazifani bajarilgan/bajarilmagan deb belgilash
- Vazifani tahrirlash
- Vazifani o'chirish
- Filtrlash: hammasi / faol / bajarilgan

## Talablar
- Python 3.10+ (tavsiya etiladi)

## O'rnatish va ishga tushirish (Windows / PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Keyin brauzerda oching: http://127.0.0.1:5000

## Ma'lumotlar bazasi
- SQLite fayli: `tasks.db` (loyiha ildizida avtomatik yaratiladi)
- Jadval: `tasks` (id, title, description, due_date, is_done, created_at)

## Loyiha tuzilmasi
```
.
├── app.py
├── requirements.txt
├── templates/
│   ├── index.html
│   └── edit.html
└── static/
    └── style.css
```

## Eslatma
`SECRET_KEY` hozircha `app.py` ichida demo qiymat. Real foydalanish uchun uni environment variable orqali bering.
