"""A drone battery."""


class Battery:
    """
    Represents a drone battery which store the below information.

      - capacity : how much energy the battery can hold (in kWh)
      - volt      : the voltage the battery uses (in Volts)
      - soc       : how charged the battery is right now (0 to 100%)
    """

    def __init__(self, capacity, volt, soc):
        """
        This saves the 3 values we pass in.
        """
        self.capacity = capacity   # how big the battery is in kWh
        self.volt = volt           # what voltage it uses in Volts
        self.soc = soc             # current charge level (0-100%)

    def __str__(self):
        """
        This controls what we see when we print() a Battery.
        Without this Python would just show something like <Battery object>.
        """
        return (
            f"Battery | Capacity: {self.capacity} kWh | "
            f"Voltage: {self.volt} V | SoC: {self.soc:.1f}%"
        )

    def charging(self, amount):
        """
        The battery charge is updated after receiving some energy.
        amount : energy added, measured in kWh

        Formula (from the brief):
            new_soc = old_soc + (100 * amount) / capacity

        Also make sure soc never goes above 100
        because a battery can't be more than 100% full.
        """

        # calculates the new charge level using the formula
        new_soc = self.soc + (100 * amount) / self.capacity

        # if it goes over 100, just set it to 100
        if new_soc > 100:
            new_soc = 100

        # save the new charge level
        self.soc = new_soc



def tester():
    """
    Creates 3 Battery objects, stores them in a list, and prints them.
    Also tests the charging method.
    """
    print("=" * 50)
    print("Testing Battery class")
    print("=" * 50)

    #Creates 3 different batteries
    battery1 = Battery(0.3, 11.1, 50)   # small, 50% charged
    battery2 = Battery(0.5, 22.2, 80)   # medium, 80% charged
    battery3 = Battery(1.2, 44.4, 20)   # large, 20% charged

    battery_list = [battery1, battery2, battery3]   #store them in a list

    print("\nAll 3 batteries:")
    for battery in battery_list:
        print(battery)

    print("\nCharging battery1 with 0.1 kWh...")
    battery1.charging(0.1)
    print(battery1)

    print("\nTrying to overcharge battery2 with 5.0 kWh...")
    battery2.charging(5.0)
    print(battery2)   # should show 100%

    print("\nAll tests done!")


if __name__ == "__main__":
    tester()
