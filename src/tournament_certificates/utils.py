from btp_connector.utils import btp_types, btp_utils
from btp_connector.utils.btp_utils import get_matches_with_player


def get_finales(matches, draw_id) -> list:
	rounds = {"Finale", "3/4"}
	return [
		m
		for m in matches
		if m.get("DrawID") == draw_id and m.get("RoundName") in rounds
	]


def check_discipline_finished(matches) -> bool:
	return all("Winner" in match for match in matches)


def get_full_name(discipline_name: str) -> str:
	# Versuche zu splitten (Format: "JE U13")
	parts = discipline_name.split()

	code = parts[0].upper()
	# Wenn der Code in unserem Mapping ist, verwende ihn
	full_name = btp_types.DISCIPLINE_TYPES[code]
	return full_name + " " + parts[1]


def add_club_names(winners: dict, clubs: list) -> dict:
	for place, players in winners.items():
		for player in players:
			club_id = player.get("ClubID")[0]
			if club_id:
				club = next((c for c in clubs if c["ID"] == club_id), None)
				if club:
					player["Club"] = club["Name"]
				else:
					raise ValueError("Club Name not found")
			else:
				raise ValueError("Club ID not found")

	return winners


def get_placed_team(game: dict, winner) -> list:
	team = []
	for player in game["players"][winner]:
		name = player["Firstname"] + " " + player["Lastname"]
		club_id = player.get("ClubID")
		team.append({"Name": name, "ClubID": club_id})

	return team


def get_winner_ko_system(draw_id: int, matches) -> dict:
	"""
	Get the winner of a KO system for a given discipline.
	"""

	winners = {}
	finales = get_finales(matches, draw_id)

	if check_discipline_finished(finales):
		winners["1"] = get_placed_team(finales[0], finales[1]["Winner"] - 1)

		winners["2"] = get_placed_team(
			finales[0], 3 - finales[1]["Winner"] - 1
		)
		winners["3"] = get_placed_team(finales[1], finales[1]["Winner"] - 1)

	return winners


def get_winner_group_system(drawID: int, matches) -> dict:
	"""
	Get the winner of a group system for a given discipline.
	"""
	winners = {}

	return winners


def get_winner(tournament_info: dict, draw: dict) -> dict:
	"""
	return winners = {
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
	:param tournament_info:
	:param draw:
	:return:
	"""
	winners = {}
	matches_with_players = btp_utils.get_matches_with_player(
		tournament_info["Result"]["Tournament"]
	)

	if draw["DrawTypeID"] in btp_types.DRAW_TYPES["KO"]:
		winners = get_winner_ko_system(draw["ID"], matches_with_players)
	elif draw["DrawTypeID"] in btp_types.DRAW_TYPES["Group"]:
		winners = get_winner_group_system(draw["ID"], matches_with_players)
	else:
		raise ValueError("Unknown Draw Type ID")

	if winners != {}:
		clubs = btp_utils.get_clubs(tournament_info["Result"]["Tournament"])
		return add_club_names(winners, clubs)
	else:
		return winners
