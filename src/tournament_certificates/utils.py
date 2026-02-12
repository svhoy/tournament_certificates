from collections import defaultdict

from btp_connector.utils import btp_types, btp_utils


def get_finales(matches, draw_id) -> list:
	rounds = {"Finale", "3/4"}
	return [
		m
		for m in matches
		if m.get("DrawID") == draw_id and m.get("RoundName") in rounds
	]


def get_group_matches(matches, draw_id) -> list:
	return [m for m in matches if m.get("DrawID") == draw_id]


def check_discipline_finished(matches) -> bool:
	return all("Winner" in match for match in matches)


def get_full_discipline_name(discipline_name: str) -> str:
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


def calculate_group_table(matches) -> list:
	table = defaultdict(
		lambda: {
			"wins": 0,
			"sets_won": 0,
			"sets_lost": 0,
			"points_won": 0,
			"points_lost": 0,
			"players": None,
		}
	)

	for match in matches:
		team1_players = match["players"][0]
		team2_players = match["players"][1]

		# Team-Key eindeutig über Player-IDs
		team1_key = tuple(p["ID"] for p in team1_players)
		team2_key = tuple(p["ID"] for p in team2_players)

		# Spieler merken
		table[team1_key]["players"] = team1_players
		table[team2_key]["players"] = team2_players

		# Sieger
		if match["Winner"] == 1:
			table[team1_key]["wins"] += 1
		elif match["Winner"] == 2:
			table[team2_key]["wins"] += 1

		# Sätze auswerten
		if "Sets" in match:
			for s in match["Sets"]["Set"]:
				t1, t2 = s["T1"], s["T2"]

				table[team1_key]["points_won"] += t1
				table[team1_key]["points_lost"] += t2
				table[team2_key]["points_won"] += t2
				table[team2_key]["points_lost"] += t1

				if t1 > t2:
					table[team1_key]["sets_won"] += 1
					table[team2_key]["sets_lost"] += 1
				else:
					table[team2_key]["sets_won"] += 1
					table[team1_key]["sets_lost"] += 1

	# Differenzen berechnen
	for team in table:
		table[team]["set_diff"] = (
			table[team]["sets_won"] - table[team]["sets_lost"]
		)
		table[team]["point_diff"] = (
			table[team]["points_won"] - table[team]["points_lost"]
		)

	# Sortieren
	ranking = sorted(
		table.items(),
		key=lambda x: (x[1]["wins"], x[1]["set_diff"], x[1]["point_diff"]),
		reverse=True,
	)

	# 🔥 Tuple + Dict zusammenführen + nur Top 3 zurückgeben
	result = [{"team_ids": team_ids, **data} for team_ids, data in ranking[:3]]

	return result


def get_winner_group_system(draw_id: int, matches, draw_size) -> dict:
	"""
	Get the winner of a group system for a given discipline.
	"""
	winners = {}
	group_matches = get_group_matches(matches, draw_id)

	top3 = calculate_group_table(group_matches)

	# Gewünschtes Format erzeugen
	for i, data in enumerate(top3):
		team = []
		for p in data["players"]:
			team.append(
				{
					"Name": f"{p['Firstname']} {p['Lastname']}",
					"ClubID": p["ClubID"],
				}
			)
		winners[i + 1] = team
	print(winners)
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
	print(draw["DrawTypeID"])
	if draw["DrawTypeID"] in btp_types.DRAW_TYPES["KO"]:
		winners = get_winner_ko_system(draw["ID"], matches_with_players)
	elif draw["DrawTypeID"] in btp_types.DRAW_TYPES["Group"]:
		winners = get_winner_group_system(
			draw["ID"], matches_with_players, draw["DrawSize"]
		)
	else:
		raise ValueError("Unknown Draw Type ID")

	if winners != {}:
		clubs = btp_utils.get_clubs(tournament_info["Result"]["Tournament"])
		return add_club_names(winners, clubs)
	else:
		return winners
