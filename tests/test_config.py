from src.config import data


def test_annual_names_stay_plain():
    assert data("eval_page.json", "annual").name == "eval_page.json"

def test_other_documents_get_a_suffix():
    assert data("eval_page.json", "interim").name == "eval_page_interim.json"
