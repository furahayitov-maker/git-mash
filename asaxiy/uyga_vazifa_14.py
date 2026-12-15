from sqlmodel import select

from .crud import kategoriya_yaratish, mahsulot_yaratish
from .database import make_engine, make_session
from .models import Buyurtma, BuyurtmaQatori, Kategoriya, Mahsulot, Mijoz
from .schemas import BuyurtmaSorovi, KategoriyaKirish, MahsulotKirish, SavatQatori
from .service import buyurtma_ber


def run() -> None:
    engine = make_engine()

    # ==========================================================
    # 1-QADAM: "Uy vazifasi daftari" (narxi=10000, qoldiq=5) va sinov mijozini tayyorlash
    # ==========================================================
    with make_session(engine) as session:
        kat = session.exec(select(Kategoriya).where(Kategoriya.nomi == "Kanselyariya")).first()
        if kat is None:
            kat = kategoriya_yaratish(
                session,
                KategoriyaKirish(nomi="Kanselyariya", tavsifi="Daftar va o'quv qurollari"),
            )

        mijoz = session.exec(select(Mijoz).where(Mijoz.telefon == "+998901112233")).first()
        if mijoz is None:
            mijoz = Mijoz(
                ism="Ali",
                familiya="Valiyev",
                telefon="+998901112233",
                manzil="Toshkent shahri",
            )
            session.add(mijoz)
            session.commit()
            session.refresh(mijoz)

        eski_daftar = session.exec(
            select(Mahsulot).where(Mahsulot.nomi == "Uy vazifasi daftari")
        ).first()
        if eski_daftar is not None:
            eski_daftar.nomi = f"Uy vazifasi daftari (eski #{eski_daftar.id})"
            session.add(eski_daftar)
            session.commit()

        daftar = mahsulot_yaratish(
            session,
            MahsulotKirish(
                kategoriya_id=kat.id,
                nomi="Uy vazifasi daftari",
                tavsifi="14-dars uy vazifasi uchun",
                narxi=10000,
                ombor_qoldigi=5,
            ),
        )
        mijoz_id = mijoz.id
        daftar_id = daftar.id
        print(
            f"[1-QADAM TAYYOR] mahsulot_id={daftar_id}, "
            f"narxi={daftar.narxi}, ombor_qoldigi={daftar.ombor_qoldigi}"
        )

    input(">> DBeaver'da 1-qadamni tekshiring (qoldiq=5) va 2-qadamga o'tish uchun ENTER bosing...")

    # ==========================================================
    # 2-QADAM: Birinchi buyurtmada 3 dona olish (qoldiq: 5 -> 2)
    # ==========================================================
    b1 = buyurtma_ber(
        engine,
        BuyurtmaSorovi(
            mijoz_id=mijoz_id,
            qatorlar=[SavatQatori(mahsulot_id=daftar_id, soni=3)],
        ),
    )
    with make_session(engine) as session:
        m = session.get(Mahsulot, daftar_id)
        print(
            f"[2-QADAM BAJARILDI] buyurtma_id={b1.id}, "
            f"umumiy_summa={b1.umumiy_summa}, ombor_qoldigi={m.ombor_qoldigi}"
        )

    input(">> DBeaver'da 2-qadamni tekshiring (qoldiq=2) va 3-qadamga o'tish uchun ENTER bosing...")

    # ==========================================================
    # 3-QADAM: Ikkinchi buyurtmada 4 dona olishga urinish (xato chiqadi, qoldiq=2 qoladi)
    # ==========================================================
    try:
        buyurtma_ber(
            engine,
            BuyurtmaSorovi(
                mijoz_id=mijoz_id,
                qatorlar=[SavatQatori(mahsulot_id=daftar_id, soni=4)],
            ),
        )
    except ValueError as err:
        with make_session(engine) as session:
            m = session.get(Mahsulot, daftar_id)
            print(
                f"[3-QADAM RAD ETILDI] Xato xabari: '{err}' | "
                f"ombor_qoldigi={m.ombor_qoldigi} (o'zgarmadi)"
            )

    input(">> DBeaver'da 3-qadamni tekshiring (qoldiq=2) va 4-qadamga o'tish uchun ENTER bosing...")

    # ==========================================================
    # 4-QADAM: Uchinchi buyurtmada qolgan 2 donani olish (qoldiq: 2 -> 0)
    # ==========================================================
    b3 = buyurtma_ber(
        engine,
        BuyurtmaSorovi(
            mijoz_id=mijoz_id,
            qatorlar=[SavatQatori(mahsulot_id=daftar_id, soni=2)],
        ),
    )
    with make_session(engine) as session:
        m = session.get(Mahsulot, daftar_id)
        print(
            f"[4-QADAM BAJARILDI] buyurtma_id={b3.id}, "
            f"umumiy_summa={b3.umumiy_summa}, ombor_qoldigi={m.ombor_qoldigi}"
        )

        qatorlar = session.exec(
            select(BuyurtmaQatori, Buyurtma)
            .join(Buyurtma, Buyurtma.id == BuyurtmaQatori.buyurtma_id)
            .where(BuyurtmaQatori.mahsulot_id == daftar_id)
            .order_by(Buyurtma.id)
        ).all()
        print("\nYakuniy saqlangan buyurtmalar:")
        for qator, buyurtma in qatorlar:
            print(
                f"  buyurtma_id={buyurtma.id}, soni={qator.soni}, "
                f"narxi={qator.narxi}, umumiy_summa={buyurtma.umumiy_summa}"
            )

    engine.dispose()


if __name__ == "__main__":
    run()