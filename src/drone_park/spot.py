"""A parking space without a charger."""

from drone_park.drone import Drone
from drone_park.battery import Battery


class Spot:
    """
    Represents one parking space (stall) in the drone park.
    A stall has NO charging station.And each stall has the following information:

    status: either 'Available' or 'Occupied'
    size: (length, width) of the space in metres
    durations: a list of how long each drone parked here (in minutes)
    """

    def __init__(self, size):
        """
        Creates a new parking spot.
        Each new spot begins as Available with a empty parking record.

        size : (length, width) tuple in metres - e.g. (1.0, 0.8)
        """
        self.size = size             # physical size of the spot
        self.status = "Available"    # always starts empty
        self.durations = []          # empty list - no parking history yet

    def __str__(self):
        """
        Prints a summary of this spot.
        Shows status, size, how many times it was used, and total time.
        """
        total_time = sum(self.durations)
        return (
            f"Spot | Size: {self.size} m | "
            f"Status: {self.status} | "
            f"Times parked: {len(self.durations)} | "
            f"Total time: {total_time} min"
        )

    def parking(self, drone, duration):
        """
        Parks a drone if the spot is free and the drone fits.
        Rotation (swapping length/width) is also tried.
        Returns True on success, False otherwise.

        duration: how long it will park, in minutes
        """
        # check 1: is the spot free?
        if self.status != "Available":
            return False

        # unpack sizes into named variables - cleaner than using [0] and [1]
        spot_length, spot_width = self.size
        drone_length, drone_width = drone.size

        # check if drone fits normally
        fits_normal = (drone_length <= spot_length and drone_width <= spot_width)

        # check if drone fits when rotated 90 degrees (swap length and width)
        fits_rotated = (drone_width <= spot_length and drone_length <= spot_width)

        # check 2: does the drone fit either way?
        if not (fits_normal or fits_rotated):
            return False

        # both checks passed - park the drone
        self.status = "Occupied"
        self.durations.append(duration)   # add this parking duration to the list
        return True

    def reset(self):

        # drone has left — mark as free but keep duration history

        self.status = "Available"

    def clear(self):

        # new day reset — free the spot and wipe the history - as each day is a completely new.

        self.status = "Available"
        self.durations = []   # start fresh



def tester():

    print("=" * 50)
    print("Testing Spot class")
    print("=" * 50)

    # create a parking spot (1.0m x 0.8m)
    spot = Spot((1.0, 0.8))
    print("\nNew spot:")
    print(spot)

    # create a small drone that should fit
    small_bat = Battery(0.5, 22.2, 70)
    small_drone = Drone("DJI Mini", small_bat, "G-MINI")
    small_drone.size = (0.3, 0.3)

    # create a big drone that won't fit
    big_bat = Battery(2.0, 48.0, 50)
    big_drone = Drone("Big Drone", big_bat, "G-BIG1")
    big_drone.size = (1.5, 1.2)

    # test 1: park the small drone
    print(f"\nParking small drone {small_drone.size} in spot {spot.size}...")
    result = spot.parking(small_drone, 45)
    print(f"  Success? {result}")
    print(spot)

    # test 2: try to park again (spot is full)
    print("\nTrying to park again in an occupied spot...")
    result2 = spot.parking(small_drone, 30)
    print(f"  Success? {result2}")   # should be False

    # test 3: reset the spot
    print("\nDrone leaves - resetting spot...")
    spot.reset()
    print(spot)   # Available, but history still shows 1 parking

    # test 4: try the big drone (too big)
    print(f"\nTrying big drone {big_drone.size} in spot {spot.size}...")
    result3 = spot.parking(big_drone, 60)
    print(f"  Success? {result3}")   # False - too big

    # test 5: park again then clear
    spot.parking(small_drone, 30)
    print("\nAfter parking then clearing for new day:")
    spot.clear()
    print(spot)   # Available, empty history

    print("\nAll tests done!")


if __name__ == "__main__":
    tester()
