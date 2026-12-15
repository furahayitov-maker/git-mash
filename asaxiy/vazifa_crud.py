from pydantic import ValidationError
from sqlmodel import select

from .crud import (
    kategoriya_yaratish,
    mahsulot_ochirish,
    mahsulot_olish,
    mahsulot_yaratish,
    mahsulot_yangilash,
    mahsulotlar_royxati,
)
from .database import make_engine, make_session
from .models import Kategoriya, Mahsulot
from .schemas import KategoriyaKirish, MahsulotKirish, MahsulotYangilash


def run() -> None:
    # 0. BAZA ULANISHI: PostgreSQL (asaxiy_db) bilan ishlash uchun engine va session ochamiz
    engine = make_engine()
    session = make_session(engine)

    kategoriya_id: int | None = None
    mahsulot_id: int | None = None

    try:
        # 1. CREATE: "Aksessuarlar" kategoriyasini olamiz yoki yaratamiz,
        # keyin unga bog'lab "USB Kabel" (narxi=25000, ombor_qoldigi=12) qo'shamiz
        mavjud_kategoriya = session.exec(
            select(Kategoriya).where(Kategoriya.nomi == "Aksessuarlar")
        ).first()
        if mavjud_kategoriya is not None:
            kategoriya = mavjud_kategoriya
        else:
            kategoriya = kategoriya_yaratish(
                session,
                KategoriyaKirish(
                    nomi="Aksessuarlar",
                    tavsifi="Kabel, adapter va boshqa aksessuarlar",
                ),
            )
        kategoriya_id = kategoriya.id

        mavjud_mahsulot = session.exec(
            select(Mahsulot).where(Mahsulot.nomi == "USB Kabel")
        ).first()
        if mavjud_mahsulot is not None:
            mahsulot = mavjud_mahsulot
        else:
            mahsulot = mahsulot_yaratish(
                session,
                MahsulotKirish(
                    kategoriya_id=kategoriya_id,
                    nomi="USB Kabel",
                    tavsifi="Tez quvvatlash kabeli",
                    narxi=25000,
                    ombor_qoldigi=12,
                ),
            )
        mahsulot_id = mahsulot.id
        print(
            f"[1. CREATE] '{mahsulot.nomi}' (id={mahsulot.id}) -> "
            f"narxi={mahsulot.narxi}, qoldiq={mahsulot.ombor_qoldigi}"
        )

        # 2. READ: Mahsulotni id bo'yicha o'qiymiz va kategoriya ichidagi mahsulotlarni sanaymiz
        olingan = mahsulot_olish(session, mahsulot_id)
        royxat = mahsulotlar_royxati(session, kategoriya_id=kategoriya_id)
        print(
            f"[2. READ] O'qildi: '{olingan.nomi}' | "
            f"'{kategoriya.nomi}' bo'limidagi mahsulotlar soni: {len(royxat)}"
        )

        # 3. UPDATE: Narxini 30000 so'mga, ombor qoldig'ini 9 donaga yangilaymiz
        yangilangan = mahsulot_yangilash(
            session,
            mahsulot_id,
            MahsulotYangilash(narxi=30000, ombor_qoldigi=9),
        )
        print(
            f"[3. UPDATE] Yangilandi: '{yangilangan.nomi}' -> "
            f"narxi={yangilangan.narxi}, qoldiq={yangilangan.ombor_qoldigi}"
        )

        # 4a. XATO TEKSHIRUVI (PYDANTIC): ombor_qoldigi=-3 -> bazaga bormasdan rad etiladi
        try:
            MahsulotKirish(
                kategoriya_id=kategoriya_id,
                nomi="Xato qoldiqli mahsulot",
                narxi=10000,
                ombor_qoldigi=-3,
            )
        except ValidationError as err:
            print(
                f"[4a. PYDANTIC] Rad etildi: "
                f"{err.errors()[0]['loc']} -> {err.errors()[0]['msg']}"
            )

        # 4b. XATO TEKSHIRUVI (CRUD FUNKSIYASI): yo'q id (999999) -> ValueError chiqaradi
        try:
            mahsulot_olish(session, 999999)
        except ValueError as err:
            print(f"[4b. CRUD FUNKSIYASI] Rad etildi: {err}")

        # 5. DELETE: Mashq oxirida sinov mahsuloti va sinov kategoriyasini o'chiramiz
        if mahsulot_id is not None:
            mahsulot_ochirish(session, mahsulot_id)
            mahsulot_id = None
            print("[5. DELETE] Sinov mahsuloti ('USB Kabel') o'chirildi")

        if mavjud_kategoriya is None and kategoriya_id is not None:
            kategoriya_ochir = session.get(Kategoriya, kategoriya_id)
            if kategoriya_ochir is not None:
                session.delete(kategoriya_ochir)
                session.commit()
                print("[5. DELETE] Sinov kategoriyasi ('Aksessuarlar') tozalandi")
    finally:
        session.close()
        engine.dispose()


if __name__ == "__main__":
    run()