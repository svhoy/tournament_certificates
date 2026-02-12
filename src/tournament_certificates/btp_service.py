from this import s

from btp_connector import BTPConnector
from btp_connector.utils import btp_msg, btp_utils

from .settings import get_setting, set_setting


class BTPService:
	def __init__(self):
		self.btp_connector = BTPConnector(get_setting("btp_client_id"))
		self.btp_connector.login()

	def load_tournament_info(self):
		return self.btp_connector.send(
			btp_msg.get_tournament_info_dict(get_setting("btp_client_id"))
		)

	@staticmethod
	def set_tournament_info_settings(tournament_info):
		set_setting("year", btp_utils.get_tournament_year(tournament_info))
		set_setting(
			"tournament", btp_utils.get_tournament_name(tournament_info)
		)

	def get_disciplines(self, tournament_info) -> list:
		disciplines = btp_utils.get_disciplines(
			tournament_info["Result"]["Tournament"]
		)

		return disciplines

	def get_draws(self, tournament_info) -> list:
		draws = btp_utils.get_draws(tournament_info["Result"]["Tournament"])

		return draws
