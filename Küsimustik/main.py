from functions import *

def main():
    while True:
        print("\n--- MENÜÜ -------------------------------")
        print("1 – Alusta küsimustikku")
        print("2 – Saada tulemused uuesti juhendajale")
        print("3 – Lisa uus küsimus")
        print("4 – Lõpeta")
        print("----------------------------------------")
        valik = input("Vali tegevus: ").strip()

        if valik == "1":
            alusta_kusimustikku()
        elif valik == "2":
            saada_tulemused_uuesti()
        elif valik == "3":
            lisa_uus_kusimus()
        elif valik == "4":
            print("Programm lõpetatud.")
            break
        else:
            print("❗ Vale valik, proovi uuesti.")


if __name__ == "__main__":
    main()
#