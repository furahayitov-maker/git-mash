from .crud import (
    kategoriya_yaratish,
    mahsulot_ochirish,
    mahsulot_olish,
    mahsulot_yangilash,
    mahsulot_yaratish,
    mahsulotlar_royxati,
)
from .database import make_engine, make_session
from .schemas import KategoriyaKirish, MahsulotKirish, MahsulotYangilash

engine = make_engine()
session = make_session(engine)

try:
    # 1. CREATE: sinov kategoriyasi va mahsuloti
    kategoriya = kategoriya_yaratish(
        session,
        KategoriyaKirish(
            nomi="Sinov kategoriyasi",
            tavsifi="CRUD mashqi uchun",
        ),
    )
    mahsulot = mahsulot_yaratish(
        session,
        MahsulotKirish(
            kategoriya_id=kategoriya.id,
            nomi="Sinov daftar",
            tavsifi="Vaqtinchalik",
            narxi=5000,
            ombor_qoldigi=10,
        ),
    )
    print("Yaratildi:", mahsulot.id, mahsulot.nomi, mahsulot.narxi)

    # 2. READ: bitta mahsulot va kategoriya bo'yicha ro'yxat
    olingan = mahsulot_olish(session, mahsulot.id)
    royxat = mahsulotlar_royxati(session, kategoriya_id=kategoriya.id)
    print("O‘qildi:", olingan.nomi, "| Kategoriya bo‘yicha soni:", len(royxat))

    # 3. UPDATE: narxni o'zgartirish
    yangilangan = mahsulot_yangilash(
        session,
        mahsulot.id,
        MahsulotYangilash(narxi=6500),
    )
    print("Yangilandi:", yangilangan.nomi, yangilangan.narxi)

    # 4. DELETE: sinov mahsulotini o'chirish
    mahsulot_ochirish(session, mahsulot.id)
    print("O‘chirildi:", mahsulot.id)

    # Sinov kategoriyasini ham tozalab qo'yamiz
    session.delete(kategoriya)
    session.commit()
    print("Sinov kategoriyasi tozalandi")
finally:
    session.close()
    engine.dispose()