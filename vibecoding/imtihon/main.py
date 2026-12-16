import sqlite3
from pathlib import Path

# Ma'lumotlar bazasi fayli va jadval nomi (aniq va izchil)
DB_NOMI = Path(__file__).resolve().parent / "vazifalar.db"
JADVAL_NOMI = "vazifalar"


def xavfsiz_kiritish(savol):
    """Foydalanuvchidan matn oladi; kiritish uzilsa ham dastur yiqilmaydi."""
    try:
        return input(savol)
    except (EOFError, KeyboardInterrupt):
        # Kiritish uzilganda xatoni yashirmaymiz, lekin dasturni ham yiqitmaymiz
        print("\nXato: kiritish bekor qilindi.")
        return ""


def ulanish_ol():
    """SQLite bazasiga ulanishni qaytaradi."""
    return sqlite3.connect(DB_NOMI)


def baza_tayyorla():
    """Jadval mavjud bo'lmasa, uni yaratadi."""
    with ulanish_ol() as conn:
        conn.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {JADVAL_NOMI} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fan TEXT NOT NULL,
                vazifa TEXT NOT NULL,
                muddat TEXT,
                bajarildi INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.commit()


def vazifa_qoshish():
    """Yangi vazifani bazaga qo'shadi."""
    print("\n--- Yangi vazifa qo'shish ---")
    fan = xavfsiz_kiritish("Fan nomi: ").strip()
    vazifa = xavfsiz_kiritish("Vazifa matni: ").strip()
    muddat = xavfsiz_kiritish("Muddat (masalan: 2026-05-20): ").strip()

    # Majburiy maydonlarni tekshirish (bo'sh Enter yoki bekor qilingan kiritish)
    if not fan:
        print("Xato: fan nomi bo'sh bo'lishi mumkin emas.")
        return
    if not vazifa:
        print("Xato: vazifa matni bo'sh bo'lishi mumkin emas.")
        return

    with ulanish_ol() as conn:
        conn.execute(
            f"INSERT INTO {JADVAL_NOMI} (fan, vazifa, muddat, bajarildi) VALUES (?, ?, ?, 0)",
            (fan, vazifa, muddat if muddat else None),
        )
        conn.commit()
    print("Vazifa muvaffaqiyatli qo'shildi.")


def vazifalar_royxati():
    """Barcha vazifalarni ekranga chiqaradi."""
    print("\n--- Vazifalar ro'yxati ---")
    with ulanish_ol() as conn:
        conn.row_factory = sqlite3.Row
        qatorlar = conn.execute(
            f"SELECT id, fan, vazifa, muddat, bajarildi FROM {JADVAL_NOMI} ORDER BY id"
        ).fetchall()

    if not qatorlar:
        print("Hozircha vazifalar yo'q.")
        return

    print(f"{'ID':<4} {'Fan':<20} {'Vazifa':<30} {'Muddat':<12} {'Holat':<12}")
    print("-" * 82)
    for qator in qatorlar:
        holat = "Bajarildi" if qator["bajarildi"] == 1 else "Bajarilmagan"
        muddat = qator["muddat"] if qator["muddat"] else "-"
        print(f"{qator['id']:<4} {qator['fan']:<20} {qator['vazifa']:<30} {muddat:<12} {holat:<12}")


def bajarildi_belgilash():
    """Tanlangan vazifani bajarildi deb belgilaydi."""
    print("\n--- Vazifani bajarildi deb belgilash ---")
    id_matn = xavfsiz_kiritish("Vazifa ID raqamini kiriting: ").strip()

    # ID ni tekshirish: bo'sh Enter yoki harf kiritilsa dastur yiqilmaydi
    if not id_matn:
        print("Xato: ID kiritilmadi (bo'sh qiymat).")
        return
    if not id_matn.isdigit():
        print("Xato: ID musbat butun son bo'lishi kerak (harf yoki noto'g'ri belgi kiritildi).")
        return
    vazifa_id = int(id_matn)

    with ulanish_ol() as conn:
        mavjud = conn.execute(
            f"SELECT id, bajarildi FROM {JADVAL_NOMI} WHERE id = ?",
            (vazifa_id,),
        ).fetchone()

        if mavjud is None:
            print(f"Xato: ID={vazifa_id} bo'lgan vazifa topilmadi.")
            return

        if mavjud[1] == 1:
            print("Bu vazifa allaqachon bajarilgan deb belgilangan.")
            return

        # WHERE sharti bor: faqat tanlangan ID yangilanadi
        conn.execute(
            f"UPDATE {JADVAL_NOMI} SET bajarildi = 1 WHERE id = ?",
            (vazifa_id,),
        )
        conn.commit()

    print("Vazifa bajarildi deb belgilandi.")


def vazifa_ochirish():
    """Tanlangan vazifani bazadan o'chiradi."""
    print("\n--- Vazifani o'chirish ---")
    id_matn = xavfsiz_kiritish("O'chiriladigan vazifa ID raqamini kiriting: ").strip()

    # ID ni tekshirish: bo'sh Enter yoki harf kiritilsa dastur yiqilmaydi
    if not id_matn:
        print("Xato: ID kiritilmadi (bo'sh qiymat).")
        return
    if not id_matn.isdigit():
        print("Xato: ID musbat butun son bo'lishi kerak (harf yoki noto'g'ri belgi kiritildi).")
        return
    vazifa_id = int(id_matn)

    with ulanish_ol() as conn:
        mavjud = conn.execute(
            f"SELECT id FROM {JADVAL_NOMI} WHERE id = ?",
            (vazifa_id,),
        ).fetchone()

        if mavjud is None:
            print(f"Xato: ID={vazifa_id} bo'lgan vazifa topilmadi.")
            return

        # WHERE sharti bor: faqat tanlangan ID o'chiriladi
        conn.execute(
            f"DELETE FROM {JADVAL_NOMI} WHERE id = ?",
            (vazifa_id,),
        )
        conn.commit()

    print("Vazifa o'chirildi.")


def menyu_korsat():
    """Asosiy menyuni ekranga chiqaradi."""
    print("\n========== VAZIFALAR MENYUSI ==========")
    print("1. Vazifa qo'shish")
    print("2. Vazifalar ro'yxati")
    print("3. Bajarildi deb belgilash")
    print("4. Vazifani o'chirish")
    print("5. Chiqish")
    print("=======================================")


def main():
    """Dasturning asosiy sikli."""
    baza_tayyorla()

    while True:
        menyu_korsat()
        tanlov = xavfsiz_kiritish("Tanlovingizni kiriting (1-5): ").strip()

        # Bo'sh Enter yoki noto'g'ri qiymat kiritilsa dastur yiqilmaydi
        if not tanlov:
            print("Xato: bo'sh tanlov. Iltimos, 1 dan 5 gacha bo'lgan son kiriting.")
            continue

        if tanlov == "1":
            vazifa_qoshish()
        elif tanlov == "2":
            vazifalar_royxati()
        elif tanlov == "3":
            bajarildi_belgilash()
        elif tanlov == "4":
            vazifa_ochirish()
        elif tanlov == "5":
            print("Dastur yakunlandi. Xayr!")
            break
        else:
            # Harf yoki boshqa noto'g'ri belgi kiritilganda aniq xabar beriladi
            print(f"Xato: '{tanlov}' noto'g'ri tanlov. Iltimos, 1 dan 5 gacha bo'lgan son kiriting.")


if __name__ == "__main__":
    main()
