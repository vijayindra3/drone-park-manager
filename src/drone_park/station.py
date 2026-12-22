"""A charging station with its price, power and voltage range."""


class Station:
    """
    A charging station, it has a unit cost (£/kwh), power rating (kW)
    Voltage range
    """

    # every station charges this fixed fee on top of the energy cost
    basicCost = 2.0   # pounds

    def __init__(self, unit_cost, rating, volt_range):
        """
        Creates a station
        unit_cost is £/kwh
        rating is kW
        volt_range as (min, max) volts

        """
        self.unitCost = unit_cost     # e.g. 0.30
        self.rating = rating          # e.g. 0.5 kW
        self.voltRange = volt_range   # e.g. (14.0, 26.0)

    def __str__(self):
        """
        Prints a summary of the station.
        """
        min_v, max_v = self.voltRange
        return (
            f"Station | Power: {self.rating} kW | "
            f"Cost: £{self.unitCost:.2f}/kWh | "
            f"Basic fee: £{Station.basicCost:.2f} | "
            f"Voltage: {min_v}-{max_v} V"
        )

    def session(self, minutes):
        """
        Calculates cost and energy for a session
        Returns (total_cost, energy) as tuple
        """
        # step 1: convert minutes to hours
        hours = minutes / 60.0

        # step 2: work out how much energy is delivered
        # power (kW) x time (hours) = energy (kWh)
        energy = self.rating * hours

        # step 3: calculate total cost using the formula from the brief
        total_cost = Station.basicCost + energy * self.unitCost

        # return both values as a tuple
        return (total_cost, energy)




def tester():
    """
    Tests the Station class with a couple of different sessions.
    """
    print("=" * 50)
    print("Testing Station class")
    print("=" * 50)

    # create two stations with different speeds and prices
    station1 = Station(0.30, 0.5, (14.0, 26.0))   # slow, cheap
    station2 = Station(0.50, 1.2, (22.0, 50.0))   # fast, pricier

    print("\nStation 1:")
    print(station1)

    print("\nStation 2:")
    print(station2)

    # test a 60-minute session on station 1
    # expected: energy = 0.5 kW x 1.0 hr = 0.5 kWh
    # cost   = 2.00 + 0.5 x 0.30 = £2.15
    print("\nStation 1 - 60 minute session:")
    cost, energy = station1.session(60)
    print(f"  Energy delivered: {energy:.3f} kWh")
    print(f"  Total cost: £{cost:.2f}")

    # test a 30-minute session on station 2
    # expected: energy = 1.2 kW x 0.5 hr = 0.6 kWh
    # cost   = 2.00 + 0.6 x 0.50 = £2.30
    print("\nStation 2 - 30 minute session:")
    cost2, energy2 = station2.session(30)
    print(f"  Energy delivered: {energy2:.3f} kWh")
    print(f"  Total cost: £{cost2:.2f}")

    print("\nAll tests done!")


if __name__ == "__main__":
    tester()
