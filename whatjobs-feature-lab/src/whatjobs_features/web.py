from __future__ import annotations

from flask import Blueprint, render_template

web = Blueprint("web", __name__)


@web.get("/")
def home():
    return render_template("index.html")


@web.get("/local-market")
def local_market_page():
    return render_template("local_market.html")


@web.get("/company-hubs")
def company_hubs_page():
    return render_template("company_hub.html")


@web.get("/career-matcher")
def career_matcher_page():
    return render_template("career_matcher.html")


@web.get("/interview-practice")
def interview_practice_page():
    return render_template("interview_practice.html")

