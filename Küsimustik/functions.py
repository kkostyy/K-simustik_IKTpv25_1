import random
import smtplib
import ssl
from email.message import EmailMessage
from datetime import datetime
import os

# --- Failide nimed ---
KYSIMUSED_FAIL = "kusimused.txt"
VASTUSED_FAIL = "vastused.txt"
TESTITUD_FAIL = "testitud.txt"
KOIK_FAIL = "koik.txt"

# --- Seaded ---
M = 3  # Mitut inimest testitakse ühes sessioonis
N = 5  # Mitut küsimust igale inimesele esitatakse
LÄVEND_PROTSENT = 0.5  # 0.5 = 50% õigeid vastuseid on vajalik sooritamiseks
TOOTJA_EMAIL = "galoorust@gmail.com"  # Õpetaja e-mail

# --- Gmail seaded ---
GMAIL_ADDRESS = "kosgaponenko@gmail.com"
GMAIL_APP_PASSWORD = "zvli iidt xdnh jtqh"


def saada_email(saaja_email, pealkiri, tekst):
    """E-kirja saatmine ilma tehniliste logideta."""
    msg = EmailMessage()
    msg.set_content(tekst)
    msg["Subject"] = pealkiri
    msg["From"] = GMAIL_ADDRESS
    msg["To"] = saaja_email

    context = ssl.create_default_context()
    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
            server.send_message(msg)
        return True
    except:
        # Kui saatmine ebaõnnestub, tagastab False ilma veateadet näitamata
        return False


def genereeri_email():
    """Küsib nime ja genereerib automaatse e-posti."""
    while True:
        nimi = input("\nSisesta vastaja nimi (Eesnimi Perenimi): ").strip()
        osad = nimi.split()
        if len(osad) >= 2:
            ees = osad[0].capitalize()
            pere = osad[1].capitalize()
            opilase_email = f"{ees.lower()}.{pere.lower()}@gmail.com"
            return f"{ees} {pere}", opilase_email
        else:
            print("❗ Palun sisesta nii ees- kui perenimi (eeskuju: Mari Maasikas)")


def loe_kusimused_ja_vastused():
    if not os.path.exists(KYSIMUSED_FAIL) or not os.path.exists(VASTUSED_FAIL):
        print("❌ Viga: Küsimuste või vastuste faili ei leitud!")
        return []
    try:
        with open(KYSIMUSED_FAIL, "r", encoding="utf-8") as fk:
            kysimused = [r.strip() for r in fk if r.strip()]
        with open(VASTUSED_FAIL, "r", encoding="utf-8") as fv:
            vastused = [r.strip().lower() for r in fv if r.strip()]
        return list(zip(kysimused, vastused))
    except:
        return []


def lisa_uus_kusimus():
    k = input("Sisesta uus küsimus: ").strip()
    v = input("Sisesta õige vastus: ").strip().lower()
    if k and v:
        with open(KYSIMUSED_FAIL, "a", encoding="utf-8") as fk: fk.write(k + "\n")
        with open(VASTUSED_FAIL, "a", encoding="utf-8") as fv: fv.write(v + "\n")
        print("✅ Küsimus lisatud!")


def saada_tulemused_uuesti():
    if os.path.exists(KOIK_FAIL):
        with open(KOIK_FAIL, "r", encoding="utf-8") as f:
            tekst = f.read()
        if saada_email(TOOTJA_EMAIL, "Korduv raport: Küsimustiku tulemused", tekst):
            print("✅ Koondraport saadeti uuesti õpetajale.")
        else:
            print("❌ E-kirja saatmine ebaõnnestus.")
    else:
        print("❌ Tulemuste faili ei leitud.")


def alusta_kusimustikku():
    kys_vas = loe_kusimused_ja_vastused()
    if not kys_vas: return

    sessiooni_tulemused = []
    testitud_nimed = set()
    if os.path.exists(TESTITUD_FAIL):
        with open(TESTITUD_FAIL, "r", encoding="utf-8") as f:
            testitud_nimed = set(r.strip().lower() for r in f if r.strip())

    while len(sessiooni_tulemused) < M:
        nimi, opilase_email = genereeri_email()

        if nimi.lower() in testitud_nimed:
            print(f"❗ {nimi} on juba küsimustikule vastanud!")
            continue

        valitud = random.sample(kys_vas, min(N, len(kys_vas)))
        oiged = 0
        print(f"\n--- Test algab: {nimi} ---")

        for k, v in valitud:
            vastus = input(f"{k} ").strip().lower()
            if vastus == v: oiged += 1

        lopuaeg = datetime.now().strftime("%H:%M:%S")
        kokku = len(valitud)
        sooritatud = oiged >= (kokku * LÄVEND_PROTSENT)
        staatus = "SOBIS" if sooritatud else "EI SOBINUD"

        opilase_tekst = (f"Tere, {nimi}!\n\n"
                         f"Sinu testi tulemused on siin:\n"
                         f"Aeg: {lopuaeg}\n"
                         f"Tulemus: {oiged} / {kokku} punkti\n"
                         f"Staatus: {staatus}\n\n"
                         f"Täname osalemise eest!")

        # Vaikne kontroll saatmise kohta
        if saada_email(opilase_email, "Sinu testi tulemused", opilase_tekst):
            print(f"✅ Tulemused saadetud õpilasele: {opilase_email}")
        else:
            print(f"❌ E-kirja saatmine ebaõnnestus aadressile: {opilase_email}")

        sessiooni_tulemused.append({
            "nimi": nimi, "email": opilase_email, "punktid": oiged,
            "kokku": kokku, "aeg": lopuaeg, "staatus": staatus
        })

        with open(TESTITUD_FAIL, "a", encoding="utf-8") as f:
            f.write(nimi.lower() + "\n")
        testitud_nimed.add(nimi.lower())

    # Koondraporti saatmine
    kuupaev = datetime.now().strftime("%d.%m.%Y")
    raport = f"KÜSIMUSTIKU KOONDRAPORT - {kuupaev}\n" + "=" * 50 + "\n\n"
    sooritajaid = 0
    for t in sessiooni_tulemused:
        raport += f"Õpilane: {t['nimi']} ({t['email']})\n"
        raport += f"Aeg: {t['aeg']} | Tulemus: {t['punktid']}/{t['kokku']} | Staatus: {t['staatus']}\n"
        raport += "-" * 40 + "\n"
        if t['staatus'] == "SOBIS": sooritajaid += 1

    raport += f"\nKOKKUVÕTE:\nSessioonil osales: {M}\nLäbis edukalt: {sooritajaid}\n"

    with open(KOIK_FAIL, "w", encoding="utf-8") as f:
        f.write(raport)

    if saada_email(TOOTJA_EMAIL, f"Koondraport - {kuupaev}", raport):
        print(f"\n✅ Koondraport edukalt saadetud õpetajale.")
    else:
        print(f"\n❌ Koondraporti saatmine õpetajale ebaõnnestus.")

    print("🏁 Kõik toimingud lõpetatud!")
    #