"""The drone park, which holds all the spaces."""

import os

from drone_park.spot import Spot
from drone_park.elot import ELot


# custom exception for when too many eLots are added
class MaxNumError(Exception):
    """
    Raised when we try to add more eLots than maxNum allows
    It inherits from the built-in Exception class.
    """
    pass


class Park:
    """
    Represents the whole drone park and stores all parking spaces in a dictionary.:
    keys= ID strings like 'p_1', 'p_2', 'e_1', 'e_2'
    values= the Spot or ELot objects

    """

    # maximum number of eLots allowed (can be changed: Park.maxNum = 10)
    maxNum = 5

    def __init__(self, name):

        #Creates a new empty park.

        self.name = name   #name of the park
        self.spaces = {}   # empty dictionary - no spaces yet

    def __str__(self):

        return f"{self.name} | Total spaces: {len(self.spaces)}"

    def _next_stall_id(self):
        """
        Finds the smallest unused stall ID.
        Stall IDs look like p_1, p_2, p_3...

        It keeps running until it finds a number not already in use.
        This means removed IDs get reused.
        """
        number = 1
        while f"p_{number}" in self.spaces:
            number += 1
        return f"p_{number}"

    def _next_elot_id(self):
        """
        Finds the smallest unused eLot ID (up to maxNum).
        eLot IDs look like e_1, e_2, e_3...

        Returns None if all eLot slots are full.
        """
        for number in range(1, Park.maxNum + 1):
            if f"e_{number}" not in self.spaces:
                return f"e_{number}"
        return None   # all slots are taken

    def add(self, space_list):
        """

        Adds spaces to the park. Stalls have no limit; eLots cap at maxNum.
        Adds as many as possible, then raises MaxNumError if any were rejected.

        The error is caught and printed - the program keeps running.

        space_list: list containing Spot/ELot objects
        """
        rejected_elots = 0   # count eLots we couldn't fit in

        for space in space_list:
            if isinstance(space, ELot):
                new_id = self._next_elot_id()    #it's a new eLot check if rooms is available.
                if new_id is None:
                    rejected_elots += 1
                else:
                    self.spaces[new_id] = space  #add the new eLot with its ID.
            else:
                new_id = self._next_stall_id()     # if its a stall we can always add it.
                self.spaces[new_id] = space

        if rejected_elots > 0:
            try:
                raise MaxNumError(
                    f"Could not add {rejected_elots} eLot(s) - "
                    f"maximum of {Park.maxNum} eLots already reached."
                )
            except MaxNumError as error:
                print(f"MaxNumError: {error}")

    def remove(self, space_id):
        """
        Deletes the parking space and free the ID for future use
        space_id : the ID to remove, e.g. 'p_2' or 'e_3'

        Returns True if removed successfully, False if ID not found.
        """
        if space_id in self.spaces:
            del self.spaces[space_id]
            return True
        else:
            print(f"  ID '{space_id}' not found in this park.")
            return False

    def numFreeLots(self):
        """
        Counts eLots that are neither Occupied nor Reserved.
        i.e.,number of eLots available.
        """
        count = 0
        for space_id, space in self.spaces.items():
            if isinstance(space, ELot) and space.status == "Available":
                count += 1
        return count

    def toFile(self, filename):
        """
        Writes information about every parking space into a text file.
        Stored as a table with column headers as ID,Type,Status,Size and Total Duration.

        filename : name of the text file to create
        """
        with open(filename, "w") as file:
            for space_id, space in self.spaces.items():

                # decide the type label
                if isinstance(space, ELot):
                    space_type = "eLot"
                else:
                    space_type = "stall"

                # add up all the parking durations
                total_duration = sum(space.durations)

                # write one line per space, items separated by tabs (\t)
                line = (
                    f"{space_id}\t"
                    f"{space_type}\t"
                    f"{space.status}\t"
                    f"{space.size}\t"
                    f"{total_duration}\n"
                )
                file.write(line)

        print(f"Park info saved to '{filename}'.")



def tester():

    from drone_park.station import Station

    print("=" * 55)
    print("Testing Park class")
    print("=" * 55)

    # create a park
    park = Park("TestPark")
    print(f"\nEmpty park: {park}")

    # create some spots and elots to add
    stalls = [Spot((1.0, 0.8)) for _ in range(3)]   # 3 stalls

    station = Station(0.30, 0.5, (14.0, 26.0))
    elots = [ELot((1.2, 1.0), station) for _ in range(4)]   # 4 eLots

    # add them all
    print("\nAdding 3 stalls and 4 eLots...")
    park.add(stalls + elots)
    print(f"Park now: {park}")

    # show all spaces
    print("\nAll spaces:")
    for pid, space in park.spaces.items():
        kind = "eLot" if isinstance(space, ELot) else "stall"
        print(f"  {pid} ({kind}) - {space.status}")

    # test: try to add too many eLots
    print("\nTrying to add 3 more eLots (only 1 slot left)...")
    extra = [ELot((1.0, 1.0), station) for _ in range(3)]
    park.add(extra)   # should show MaxNumError for 2 of them

    # test: count free eLots
    print(f"\nFree eLots: {park.numFreeLots()}")

    # test: remove a space
    print("\nRemoving p_1...")
    result = park.remove("p_1")
    print(f"  Removed? {result}")
    print(f"Park now: {park}")

    # test: write to file
    print("\nSaving to 'outputs/test_output.txt'...")
    os.makedirs("outputs", exist_ok=True)
    park.toFile("outputs/test_output.txt")

    print("\nAll tests done!")


if __name__ == "__main__":
    tester()
