from pathlib import Path

import openpyxl

BASE_DIR = Path(__file__).resolve().parent
TEXT_FILE_PATH = BASE_DIR / "Phone_Number_and_Email_Address.txt"
EXCEL_FILE_PATH = BASE_DIR / "Phone_Numbers_and_Emails.xlsx"


def main():
    if not TEXT_FILE_PATH.exists():
        print(f"Input file not found: {TEXT_FILE_PATH}")
        return

    workbook = openpyxl.Workbook()
    sheet = workbook.active

    with TEXT_FILE_PATH.open("r", encoding="utf-8") as file:
        lines = file.readlines()

    for index, line in enumerate(lines, start=1):
        sheet.cell(row=index, column=1).value = line.strip()

    workbook.save(EXCEL_FILE_PATH)
    print(f"Excel file created: {EXCEL_FILE_PATH}")


if __name__ == "__main__":
    main()
