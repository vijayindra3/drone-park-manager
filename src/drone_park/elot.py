"""A parking space with a charger."""

# ELot inherits from Spot, so we need to import it
from drone_park.spot import Spot
from drone_park.card import Card
from drone_park.station import Station
from drone_park.drone import Drone
from drone_park.battery import Battery


class ELot(Spot):
    """
    parking space with charging station.
    inherits from spit and add s charging capability.
    """

    def __init__(self, size, station):
        """
        Sets up a new ELot with a size and charging station.
        """
        # sets up size, status and duration from the parent spot class.
        super().__init__(size)

        # now add the ELot-specific things
        self.station = station    # the charger at this spot
        self.sessions = []        # list of charging durations in minutes
        self.status = "Available" # start as available

    def __str__(self):
        """
        Extends the Spot description to also show charging info.
        We call super().__str__() first to get the Spot part,
        then add the ELot extras on top.
        """
        spot_info = super().__str__()
        total_charging = sum(self.sessions)
        return (
            f"{spot_info} | "
            f"Charging sessions: {len(self.sessions)} | "
            f"Total charging time: {total_charging} min"
        )

    def update(self, new_status):
        """
        Updates the elot status. only accepts available, occupied or reserved.
        """
        allowed = ["Available", "Occupied", "Reserved"]
        if new_status in allowed:
            self.status = new_status
        else:
            print(f"  '{new_status}' is not a valid status. No change made.")

    def parking(self, drone, duration):
        """
        Parks a drone.
        Adds a reserved check on top of parent's parking logic.
        """
        # extra check for ELots - Reserved blocks parking
        if self.status == "Reserved":
            print("  This spot is reserved - cannot park here.")
            return False

        # let Spot's parking() handle the rest (size check, status update etc.)
        return super().parking(drone, duration)

    def charging(self, card, drone, max_duration, desired_soc):
        """
        Charges a drone, returns true if successful
        False if credit or voltage check fails.

        """
        battery = drone.battery    # shortcut
        station = self.station     # shortcut

        # step 1: how much charge do we still need to add?
        soc_needed = desired_soc - battery.soc
        if soc_needed <= 0:
            print("  Battery is already at or above the desired level.")
            return False

        # step 2: convert % charge needed into kWh of energy needed
        # e.g. need 60% more, battery is 0.5 kWh -> need 0.30 kWh
        energy_needed = (soc_needed / 100.0) * battery.capacity

        # step 3: work out how many minutes that takes
        # energy / power = hours, then x60 = minutes
        minutes_needed = (energy_needed / station.rating) * 60.0

        # step 4: don't go over max_duration
        # min() picks whichever is smaller
        actual_minutes = min(minutes_needed, max_duration)

        # step 5: ask the station to calculate cost and energy for actual_minutes
        total_cost, energy_transferred = station.session(actual_minutes)

        # step 6a: check the card has enough credit
        if card.credit < total_cost:
            print(f"  Not enough credit. Need £{total_cost:.2f}, "
                  f"card has £{card.credit:.2f}.")
            return False

        # step 6b: check the battery voltage is compatible with this station
        min_v, max_v = station.voltRange
        if not (min_v <= battery.volt <= max_v):
            print(f"  Voltage mismatch! Battery is {battery.volt}V, "
                  f"station needs {min_v}-{max_v}V.")
            return False

        # step 7: all checks passed - do the charging
        card.pay(total_cost)                    # take money from card
        drone.charging(energy_transferred)      # charge the battery
        self.sessions.append(actual_minutes)    # record session length

        print(f"  Charged for {actual_minutes:.1f} min | "
              f"Energy: {energy_transferred:.3f} kWh | "
              f"Cost: £{total_cost:.2f}")
        return True

def tester():
    """
    Tests the ELot class - parking, reserving, and charging.
    """
    print("=" * 55)
    print("Testing ELot class")
    print("=" * 55)

    # set up a station, an elot, a drone, and a card
    station = Station(0.30, 0.5, (14.0, 26.0))
    elot = ELot((1.0, 1.0), station)

    battery = Battery(0.5, 22.2, 30)   # 30% charged
    drone = Drone("DJI Mavic 3", battery, "G-TEST")
    drone.size = (0.5, 0.4)

    card = Card(20.0, 50.0)   # £20 credit

    print("\nFresh eLot:")
    print(elot)

    # test 1: reserve then try to park
    print("\nReserving the eLot then trying to park...")
    elot.update("Reserved")
    result = elot.parking(drone, 60)
    print(f"  Parking worked? {result}")   # should be False

    # test 2: make available and park
    elot.update("Available")
    print("\nMaking available and parking (60 min)...")
    result2 = elot.parking(drone, 60)
    print(f"  Parking worked? {result2}")

    # test 3: charge the drone
    print(f"\nBattery before charging: {battery.soc:.1f}%")
    print(f"Card credit before: £{card.credit:.2f}")
    success = elot.charging(card, drone, max_duration=60, desired_soc=90)
    print(f"  Charging worked? {success}")
    print(f"Battery after charging: {battery.soc:.1f}%")
    print(f"Card credit after: £{card.credit:.2f}")

    print("\nFinal eLot state:")
    print(elot)

    print("\nAll tests done!")


if __name__ == "__main__":
    tester()
