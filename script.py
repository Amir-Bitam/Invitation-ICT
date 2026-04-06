from pathlib import Path
import re
import unicodedata
from pypdf import PdfReader, PdfWriter

INPUT_PDF = "Invitation ambassadeurs.pdf"
OUTPUT_DIR = "pdf_separes"


def clean_filename(text: str) -> str:
    """Nettoie un texte pour qu'il puisse servir de nom de fichier."""
    text = text.strip()

    # enlever les accents
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))

    # enlever caractères interdits dans les noms de fichiers
    text = re.sub(r'[<>:"/\\|?*]', "", text)

    # remplacer plusieurs espaces par un seul
    text = re.sub(r"\s+", " ", text).strip()

    return text


def extract_name_from_page(text: str, page_number: int) -> str:
    """
    Cherche une ligne du type :
    'Ambassadeur du Ghana'
    et la retourne comme nom du fichier.
    """
    if not text:
        return f"page_{page_number + 1}"

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    # priorité : ligne contenant "Ambassadeur"
    for line in lines:
        if re.search(r"\bAmbassadeur\b", line, re.IGNORECASE):
            return clean_filename(line)

    # si rien trouvé
    return f"page_{page_number + 1}"


def split_pdf():
    input_path = Path(INPUT_PDF)
    output_path = Path(OUTPUT_DIR)
    output_path.mkdir(exist_ok=True)

    reader = PdfReader(str(input_path))
    used_names = {}

    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        base_name = extract_name_from_page(text, i)

        # gérer les doublons
        if base_name in used_names:
            used_names[base_name] += 1
            filename = f"{base_name}_{used_names[base_name]}.pdf"
        else:
            used_names[base_name] = 1
            filename = f"{base_name}.pdf"

        writer = PdfWriter()
        writer.add_page(page)

        output_file = output_path / filename
        with open(output_file, "wb") as f:
            writer.write(f)

        print(f"Page {i + 1} -> {filename}")

    print("Terminé.")


if __name__ == "__main__":
    split_pdf()