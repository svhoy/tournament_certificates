"""
Certificate generation module. Feed with a dictionary of winners.
"""

import pathlib

from jinja2 import Environment, FileSystemLoader
from weasyprint import CSS, HTML

from .settings import get_settings


class Certificate:
    environment: Environment
    winner_style: CSS

    settings: dict
    folder: str

    def __init__(self):
        self.environment = Environment(loader=FileSystemLoader("templates"))
        self.settings = get_settings()

        self.folder = (
            "data/" + self.settings["year"] + "_" + self.settings["tournament"]
        )
        self.check_folder()

    def check_folder(self):
        ordner = pathlib.Path(self.folder)
        if not ordner.exists():
            ordner.mkdir(parents=True)

    def create_certificate(self, winners: dict, discipline: str):
        main_html = self.environment.get_template("html/main.html")
        css = self.environment.get_template("style/style.css")
        css = CSS(string=css.render())

        html = HTML(
            string=main_html.render(
                pages=self.create_pages(winners, discipline),
            )
        )

        file_name = discipline.replace(" ", "_")

        html.write_pdf(
            f"{self.folder}/{file_name}.pdf",
            stylesheets=[css, self.winner_style],
        )

    def add_player(
        self,
        winner: list,
    ) -> str:
        html = self.environment.get_template("html/winner.html")
        print(winner)
        return html.render(winners=winner)

    def add_pages(self, place: int, players: list[dict], discipline) -> str:
        """
        Add a page break to the HTML string.
        """
        page_html = self.environment.get_template("html/page.html")
        bg_path = pathlib.Path(self.settings["bg_img"]).absolute().as_uri()
        sign_left_img = pathlib.Path(self.settings["sign_left_img"]).absolute().as_uri()
        sign_right_img = (
            pathlib.Path(self.settings["sign_right_img"]).absolute().as_uri()
        )

        if len(players) < 2:
            style = self.environment.get_template("style/style_single.css")
            self.winner_style = CSS(string=style.render())
            return page_html.render(
                place=place,
                winner=self.add_player(players),
                discipline=discipline,
                settings=self.settings,
                bg_img=bg_path,
                sign_left_img=sign_left_img,
                sign_right_img=sign_right_img,
            )

        style = self.environment.get_template("style/style_double.css")
        self.winner_style = CSS(string=style.render())
        pages_str = page_html.render(
            place=place,
            winner=self.add_player(players),
            settings=self.settings,
            discipline=discipline,
            bg_img=bg_path,
            sign_left_img=sign_left_img,
            sign_right_img=sign_right_img,
        )

        players = players[1:] + players[:1]
        pages_str += "\n<div class='page-break'></div>"
        pages_str += page_html.render(
            place=place,
            winner=self.add_player(players),
            settings=self.settings,
            discipline=discipline,
            bg_img=bg_path,
            sign_left_img=sign_left_img,
            sign_right_img=sign_right_img,
        )

        return pages_str

    def create_pages(self, winners: dict, discipline) -> str:
        """
        Create the HTML string for all pages.
        """
        pages_str = ""
        print(winners)
        for key, value in winners.items():
            pages_str += self.add_pages(key, value, discipline)
            if key != 3:
                pages_str += "\n<div class='page-break'></div>"

        return pages_str
