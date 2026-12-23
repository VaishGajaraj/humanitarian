from datetime import date

from hcommon.chirps_pentad import pentad_of, previous_pentad, url


def test_pentads_split_months_into_six():
    assert pentad_of(date(2024, 6, 1)) == (2024, 6, 1)
    assert pentad_of(date(2024, 6, 5)) == (2024, 6, 1)
    assert pentad_of(date(2024, 6, 6)) == (2024, 6, 2)
    assert pentad_of(date(2024, 6, 26)) == (2024, 6, 6)
    assert pentad_of(date(2024, 1, 31)) == (2024, 1, 6)


def test_previous_pentad_crosses_months_and_years():
    assert previous_pentad((2024, 6, 3)) == (2024, 6, 2)
    assert previous_pentad((2024, 3, 1)) == (2024, 2, 6)
    assert previous_pentad((2024, 1, 1)) == (2023, 12, 6)


def test_url_matches_the_server_layout():
    assert url((2021, 7, 4)).endswith("/pentads/africa/tifs/chirps-v3.0.2021.07.4.tif")
