from pydantic import ValidationError

from .crud import (
    kategoriya_yaratish,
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
    # 1. "Elektronika" kategoriyasini yaratish (yoki mavjudini olish)
    from sqlmodel import select

    from .models import Kategoriya

    elektronika = session.exec(
        select(Kategoriya).where(Kategoriya.nomi == "Elektronika")
    ).first()
    if elektronika is None:
        elektronika = kategoriya_yaratish(
            session,
            KategoriyaKirish(
                nomi="Elektronika",
                tavsifi="Kompyuter va elektron qurilmalar",
            ),
        )
    print(f"Kategoriya: id={elektronika.id}, nomi={elektronika.nomi}")

    # 2. CREATE: Sichqonchani 80 000 so'm, 4 dona bilan qo'shish
    sichqoncha = mahsulot_yaratish(
        session,
        MahsulotKirish(
            kategoriya_id=elektronika.id,
            nomi="Sichqoncha",
            tavsifi="Simsiz kompyuter sichqonchasi",
            narxi=80000,
            ombor_qoldigi=4,
        ),
    )
    print(
        f"CREATE -> id={sichqoncha.id}, nomi={sichqoncha.nomi}, "
        f"narxi={sichqoncha.narxi}, qoldiq={sichqoncha.ombor_qoldigi}"
    )

    # 3. READ: ID bo'yicha o'qish va Elektronika ro'yxatini tekshirish
    oqilgan = mahsulot_olish(session, sichqoncha.id)
    royxat = mahsulotlar_royxati(session, kategoriya_id=elektronika.id)
    print(
        f"READ -> olingan={oqilgan.nomi} ({oqilgan.narxi}), "
        f"Elektronika mahsulotlari soni={len(royxat)}"
    )

    # 4. UPDATE: Narxni 95 000 so'mga yangilash
    yangilangan = mahsulot_yangilash(
        session,
        sichqoncha.id,
        MahsulotYangilash(narxi=95000),
    )
    print(
        f"UPDATE -> nomi={yangilangan.nomi}, yangi_narxi={yangilangan.narxi}, "
        f"qoldiq={yangilangan.ombor_qoldigi}"
    )

    # 5. Sinov A: narxi=0 -> Pydantic rad etadi
    try:
        MahsulotKirish(
            kategoriya_id=elektronika.id,
            nomi="Bepul Sichqoncha",
            narxi=0,
            ombor_qoldigi=4,
        )
    except ValidationError as err:
        print("SINOV (narxi=0) -> Pydantic rad etdi:", err.errors()[0]["msg"])

    # 6. Sinov B: mavjud bo'lmagan kategoriya_id -> mahsulot_yaratish funksiyasi rad etadi
    try:
        mahsulot_yaratish(
            session,
            MahsulotKirish(
                kategoriya_id=999999,
                nomi="Notog'ri Kategoriyali Mahsulot",
                narxi=50000,
                ombor_qoldigi=2,
            ),
        )
    except ValueError as err:
        print("SINOV (yo'q kategoriya_id) -> Funksiya rad etdi:", err)

    print("DBeaver'da tekshirish uchun Sichqoncha bazada saqlandi. ID:", sichqoncha.id)
finally:
    session.close()
    engine.dispose()