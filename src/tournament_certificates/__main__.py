from .btp_service import BTPService
from .certificates import Certificate


def main():
    btp = BTPService()
    tournament_info = btp.load_tournament_info()
    btp.set_tournament_info_settings(tournament_info)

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

    test = Certificate()
    test.create_certificate(winners, "Jungeneinzel U19")


if __name__ == "__main__":
    main()
