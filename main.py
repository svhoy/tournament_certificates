from tournament_certificates import certificates


def main():
    winners = {
        1: [
            {"name": "Max Mustermann", "club": "TSV Musterstadt"},
            {"name": "Erika Mustermann", "club": "TSV Musterstadt"},
        ],
        2: [
            {"name": "Hans Wurst", "club": "TSV Wursthausen"},
            {"name": "Anna Wurst", "club": "TSV Wursthausen"},
        ],
        3: [
            {"name": "Peter Lustig", "club": "TSV Lustigstadt"},
            {"name": "Lena Lustig", "club": "TSV Lustigstadt"},
        ],
    }

    test = certificates.Certificate()
    test.create_certificate(winners, "Jungeneinzel U19")


if __name__ == "__main__":
    main()
