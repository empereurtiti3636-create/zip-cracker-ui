import zipfile


def count_words(dico_path: str) -> int:
    """Compte le nombre de mots non vides dans le dictionnaire."""
    with open(dico_path, "r", encoding="utf-8", errors="ignore") as f:
        return sum(1 for line in f if line.strip())


def get_smallest_file(zip_path: str) -> str:
    """Retourne le nom du fichier le plus léger dans l'archive (cible optimale)."""
    with zipfile.ZipFile(zip_path, "r") as zf:
        return min(zf.infolist(), key=lambda x: x.file_size).filename


def try_password(zf: zipfile.ZipFile, target_file: str, password: str) -> bool:
    """Teste un mot de passe sur un fichier cible. Retourne True si correct."""
    try:
        zf.read(target_file, pwd=bytes(password, "utf-8"))
        return True
    except (RuntimeError, ValueError, zipfile.BadZipFile):
        return False
