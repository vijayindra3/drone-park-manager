import pytest

from drone_park import simulator
from drone_park.battery import Battery
from drone_park.card import Card
from drone_park.drone import Drone
from drone_park.elot import ELot
from drone_park.park import Park
from drone_park.spot import Spot
from drone_park.station import Station


def make_drone(volt=22.2, soc=30, size=(0.5, 0.4)):
    drone = Drone("Test", Battery(0.5, volt, soc), "G-TEST")
    drone.size = size
    return drone


@pytest.fixture
def elot():
    return ELot((1.0, 1.0), Station(0.30, 0.5, (14.0, 26.0)))


def test_battery_stops_at_100_percent():
    battery = Battery(0.3, 11.1, 50)
    battery.charging(0.03)
    assert battery.soc == pytest.approx(60)
    battery.charging(5)
    assert battery.soc == 100


def test_card_credit_stays_within_its_limits():
    card = Card(100, 30)
    assert card.credit == 30
    assert not card.pay(31)
    assert card.credit == 30
    card.credit = -5
    assert card.credit == 0


def test_station_cost_and_energy():
    cost, energy = Station(0.30, 0.5, (14, 26)).session(60)
    assert (cost, energy) == (pytest.approx(2.15), pytest.approx(0.5))


def test_drone_can_be_rotated_to_fit():
    spot = Spot((1.0, 0.5))
    assert spot.parking(make_drone(size=(0.5, 1.0)), 30)
    assert not spot.parking(make_drone(), 30)  # already occupied
    spot.reset()
    assert not spot.parking(make_drone(size=(1.1, 0.4)), 30)  # too long


def test_charging_updates_battery_card_and_sessions(elot):
    card, drone = Card(20, 50), make_drone()
    assert elot.charging(card, drone, max_duration=60, desired_soc=90)
    assert drone.get_soc() == pytest.approx(90)
    assert card.credit == pytest.approx(17.91)
    assert elot.sessions == [pytest.approx(36)]


@pytest.mark.parametrize("credit, volt, soc", [(1, 22.2, 30), (20, 48, 30), (20, 22.2, 95)])
def test_refused_charging_changes_nothing(elot, credit, volt, soc):
    card, drone = Card(credit, 50), make_drone(volt, soc)
    assert not elot.charging(card, drone, max_duration=60, desired_soc=90)
    assert (card.credit, drone.get_soc(), elot.sessions) == (credit, soc, [])


def test_reserved_space_refuses_parking(elot):
    elot.update("Reserved")
    assert not elot.parking(make_drone(), 30)


def test_park_limits_chargers_and_reuses_ids(elot, capsys):
    park = Park("Test")
    park.add([Spot((1, 1)), Spot((1, 1))] + [ELot((1, 1), elot.station) for _ in range(7)])
    assert len(park.spaces) == 7  # 2 stalls and the maximum of 5 eLots
    assert "Could not add 2 eLot(s)" in capsys.readouterr().out
    assert park.numFreeLots() == 5
    park.remove("p_1")
    park.add([Spot((2, 2))])
    assert park.spaces["p_1"].size == (2, 2)


def test_simulation_writes_report_and_chart(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    simulator.main()
    assert len((tmp_path / "outputs/norPark.txt").read_text().splitlines()) == 10
    assert (tmp_path / "outputs/chart.png").read_bytes().startswith(b"\x89PNG")
