"""A drone and its battery."""


from drone_park.battery import Battery


class Drone:
    """
    Represents a drone (UAV).Each drone has below information.
    model: the model name of the drone (e.g. 'DJI Mavic 3')
    reg: registration number  (e.g. 'G-DRNE')
    battery: a Battery information from Task 1
    size: physical size of the drone as (length, width) in metres
    """

    def __init__(self, model, battery, reg):
        self.model = model         # e.g. "DJI Mavic 3"
        self.battery = battery     # the Battery object inside this drone
        self.reg = reg             # e.g. "G-DRNE"
        self.size = (0.3, 0.3)    # default size: 30cm x 30cm (can be changed later)

    def __str__(self):
        """
        Shows the battery info inside it along with model,reg and size.
        """
        return (
            f"Drone: {self.model} | "
            f"Reg: {self.reg} | "
            f"Size: {self.size} m | "
            f"Battery -> {self.battery}"
        )

    def charging(self, amount):
        """
        Charges the drones battery.
        amount:energy to add in kWh
        """
        self.battery.charging(amount)

    def get_soc(self):
        #Returns the current battery charge level (0-100).
        return self.battery.soc

    def is_low_battery(self, threshold=20):
        """
        Returns True if the battery is low (at or below the threshold).
        Default threshold is 20%.
        """
        return self.battery.soc <= threshold



def tester():
    """
    Tests the Drone class - creates drones and checks all the methods.
    """
    print("=" * 50)
    print("Testing Drone class")
    print("=" * 50)

    # create batteries first
    bat1 = Battery(0.5, 22.2, 60)   # 60% charged
    bat2 = Battery(1.2, 44.4, 15)   # 15% charged (low!)

    # create drones
    drone1 = Drone("DJI Mavic 3", bat1, "G-DJI1")
    drone2 = Drone("Skydio 2+", bat2, "G-SKY1")


    drone2.size = (0.5, 0.4)       # give drone2 a bigger size

    print("\nDrone 1:")
    print(drone1)

    print("\nDrone 2:")
    print(drone2)

    # test low battery check
    print(f"\nIs drone1 battery low? {drone1.is_low_battery()}")   # False (60%)
    print(f"Is drone2 battery low? {drone2.is_low_battery()}")    # True  (15%)

    # test charging
    print("\nCharging drone2 with 0.3 kWh...")
    drone2.charging(0.3)
    print(f"drone2 battery after charging: {drone2.get_soc():.1f}%")

    print("\nAll tests done!")


if __name__ == "__main__":
    tester()
