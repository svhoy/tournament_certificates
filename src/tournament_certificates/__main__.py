from .btp_service import BTPService
from .certificates import Certificate
from .utils import get_full_discipline_name, get_winner


def get_input() -> int:
	_input = input("Gebe Disziplin ID ein: ")
	print("Eingegeben:", _input)
	return int(_input)


def main():
	btp = BTPService()
	tournament_info = btp.load_tournament_info()
	btp.set_tournament_info_settings(tournament_info)

	disciplines = btp.get_disciplines(tournament_info)

	for discipline in disciplines:
		print(f"{discipline['ID']}: {discipline['Name']}")

	wait_for_input = True
	discipline = {}
	while wait_for_input:
		_input = get_input()
		if _input in [discipline["ID"] for discipline in disciplines]:
			wait_for_input = False
			discipline = next(
				discipline
				for discipline in disciplines
				if discipline["ID"] == _input
			)

	print(f"Disziplin ausgewählt: {discipline['ID']} - {discipline['Name']}")
	print("Erstelle Sieger-Urkunden...")

	draws = btp.get_draws(tournament_info)
	draw = next((e for e in draws if e["EventID"] == discipline["ID"]), None)
	winner = get_winner(tournament_info, draw)

	certificate = Certificate()
	certificate.create_certificate(
		winner, get_full_discipline_name(discipline["Name"])
	)


if __name__ == "__main__":
	main()
