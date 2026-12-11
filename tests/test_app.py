import sqlite3

import app as blog_app


def test_root_route_is_registered_once():
    root_rules = [rule for rule in blog_app.app.url_map.iter_rules() if rule.rule == "/"]
    assert len(root_rules) == 1


def test_static_pages_render():
    client = blog_app.app.test_client()
    for path in ("/", "/home", "/about", "/contribute"):
        response = client.get(path)
        assert response.status_code == 200


def test_missing_article_returns_404():
    response = blog_app.app.test_client().get("/article/does-not-exist")
    assert response.status_code == 404


def test_article_lists_use_parameterized_database_queries(tmp_path, monkeypatch):
    database = tmp_path / "articles.db"
    with sqlite3.connect(database) as connection:
        connection.execute(
            "CREATE TABLE articles (id INTEGER PRIMARY KEY, title TEXT, summary TEXT, tag TEXT, contributor TEXT)"
        )
        connection.execute(
            "INSERT INTO articles (title, summary, tag, contributor) VALUES (?, ?, ?, ?)",
            ("Example", "Summary", "Testing", "Contributor"),
        )

    real_connect = sqlite3.connect
    monkeypatch.setattr(blog_app.sqlite3, "connect", lambda _path: real_connect(database))
    client = blog_app.app.test_client()
    assert client.get("/articles").status_code == 200
    assert client.get("/playlist").status_code == 200
    assert blog_app.get_articles_by_tag("Testing") == [
        {"title": "Example", "summary": "Summary", "tag": "Testing", "contributor": "Contributor"}
    ]


def test_unknown_tag_returns_empty_list(tmp_path, monkeypatch):
    database = tmp_path / "articles.db"
    with sqlite3.connect(database) as connection:
        connection.execute("CREATE TABLE articles (title TEXT, summary TEXT, tag TEXT, contributor TEXT)")
    real_connect = sqlite3.connect
    monkeypatch.setattr(blog_app.sqlite3, "connect", lambda _path: real_connect(database))
    assert blog_app.get_articles_by_tag("missing") == []