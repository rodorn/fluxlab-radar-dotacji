import datetime as dt

from radar.filters import SpecFilter
from radar.models import Nabor


def _n(**kw):
    base = dict(source="X", program="P", title="T", region="mazowieckie", link="l")
    base.update(kw)
    return Nabor(**base)


def test_region_filter():
    f = SpecFilter(regions=["mazowieckie"])
    assert f.matches(_n(region="mazowieckie"))
    assert not f.matches(_n(region="śląskie"))


def test_empty_region_matches_all():
    f = SpecFilter(regions=[])
    assert f.matches(_n(region="cokolwiek"))


def test_beneficiary_filter():
    f = SpecFilter(beneficiary_types=["MŚP"])
    assert f.matches(_n(beneficiary_type="MŚP"))
    assert not f.matches(_n(beneficiary_type="JST"))


def test_keyword_filter_on_title_and_program():
    f = SpecFilter(keywords=["innowac"])
    assert f.matches(_n(title="Wsparcie innowacji w firmach"))
    assert f.matches(_n(program="Program innowacyjny", title="Coś"))
    assert not f.matches(_n(program="P", title="Usługi społeczne"))


def test_combined_and_logic():
    f = SpecFilter(regions=["mazowieckie"], beneficiary_types=["MŚP"], keywords=["b+r"])
    ok = _n(region="mazowieckie", beneficiary_type="MŚP", title="Prace B+R")
    assert f.matches(ok)
    # zły region mimo reszty pasującej
    assert not f.matches(
        _n(region="lubelskie", beneficiary_type="MŚP", title="Prace B+R")
    )
    # brak słowa-klucza
    assert not f.matches(
        _n(region="mazowieckie", beneficiary_type="MŚP", title="Usługi")
    )


def test_apply_returns_subset():
    f = SpecFilter(beneficiary_types=["MŚP"])
    items = [
        _n(beneficiary_type="MŚP"),
        _n(beneficiary_type="JST"),
        _n(beneficiary_type="MŚP"),
    ]
    assert len(f.apply(items)) == 2
