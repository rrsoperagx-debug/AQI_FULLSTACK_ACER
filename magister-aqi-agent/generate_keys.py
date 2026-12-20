from signing import generate_keypair

PRIVATE_KEY = "secrets/simulator-001-private.pem"
PUBLIC_KEY = "secrets/simulator-001-public.pem"

if __name__ == "__main__":
    generate_keypair(PRIVATE_KEY, PUBLIC_KEY)
    print(f"Klucz prywatny: {PRIVATE_KEY}")
    print(f"Klucz publiczny: {PUBLIC_KEY}")
