"""Simulate a day at norPark, then save a report and a chart."""

import random
import os

os.environ["TK_SILENCE_DEPRECATION"] = "1"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from drone_park.battery import Battery
from drone_park.drone   import Drone
from drone_park.spot    import Spot
from drone_park.card    import Card
from drone_park.station import Station
from drone_park.elot    import ELot
from drone_park.park    import Park


def main():
    print("=" * 55)
    print("norPark Simulator")
    print("=" * 55)

    station_A = Station(unit_cost=0.25, rating=0.5, volt_range=(14.0, 26.0))
    station_B = Station(unit_cost=0.30, rating=0.8, volt_range=(20.0, 30.0))
    station_C = Station(unit_cost=0.40, rating=1.2, volt_range=(22.0, 50.0))
    station_D = Station(unit_cost=0.50, rating=2.0, volt_range=(40.0, 60.0))

    print("\n4 stations created:")
    print("  A:", station_A)
    print("  B:", station_B)
    print("  C:", station_C)
    print("  D:", station_D)



    stall1 = Spot((1.2, 1.0))
    stall2 = Spot((1.2, 1.0))
    stall3 = Spot((1.5, 1.2))
    stall4 = Spot((1.5, 1.2))
    stall5 = Spot((1.0, 0.8))
    stall6 = Spot((1.0, 0.8))

    stalls = [stall1, stall2, stall3, stall4, stall5, stall6]
    print("\n" + str(len(stalls)) + " stalls created.")


    # Task 8c - create 4 eLots, one for each station
    elot_A = ELot((1.2, 1.0), station_A)
    elot_B = ELot((1.2, 1.0), station_B)
    elot_C = ELot((1.5, 1.2), station_C)
    elot_D = ELot((1.5, 1.2), station_D)

    elots = [elot_A, elot_B, elot_C, elot_D]
    print(str(len(elots)) + " eLots created.")


    # Task 8d - create norPark and add all 10 spaces
    norPark = Park("norPark")
    norPark.add(stalls + elots)

    print("\n" + str(norPark))
    print("All spaces:")
    for pid, space in norPark.spaces.items():
        kind = "eLot" if isinstance(space, ELot) else "stall"
        print("  " + pid + " (" + kind + ", " + str(space.size) + " m) - " + space.status)


    # Task 8e - simulate 3 parking events for each eLot
    # events 1 and 2 include a charging session


    print("\n" + "=" * 55)
    print("Simulating parking events...")
    print("=" * 55)

    # drone details matched to each eLot's station voltage range
    # format: (model, capacity kWh, voltage V, starting SoC %, size)
    drone_info = [
        ("DJI Mavic 3",    0.5,  22.2, 30, (0.5, 0.4)),   # station A: 14-26V
        ("Skydio 2+",      0.7,  25.0, 25, (0.6, 0.5)),   # station B: 20-30V
        ("Autel EVO Nano", 0.5,  26.0, 35, (0.4, 0.3)),   # station C: 22-50V
        ("DJI Inspire 3",  1.5,  44.4, 40, (0.8, 0.7)),   # station D: 40-60V
    ]

    # loop through each eLot and run 3 parking events
    counter = 0
    for pid, space in norPark.spaces.items():
        if not isinstance(space, ELot):
            continue

        elot = space
        model, capacity, voltage, start_soc, drone_size = drone_info[counter]
        counter += 1

        print("\n--- " + pid + " (Station: " + str(elot.station.rating) +
              " kW, £" + str(elot.station.unitCost) + "/kWh) ---")

        for event_num in range(1, 4):   # events 1, 2, 3

            # random parking duration between 20 and 120 minutes
            park_duration = random.randint(20, 120)

            # fresh drone and battery for each event
            bat   = Battery(capacity, voltage, start_soc)
            drone = Drone(model, bat, "G-" + model[:3].upper() + str(event_num))
            drone.size = drone_size

            print("\n  Event " + str(event_num) + ": " + drone.model +
                  " | Battery: " + str(bat.soc) + "%" +
                  " | Parking: " + str(park_duration) + " min")

            # park the drone
            parked = elot.parking(drone, park_duration)
            if not parked:
                elot.reset()
                elot.parking(drone, park_duration)

            # events 1 and 2 include a charging session
            if event_num in (1, 2):
                card = Card(amount_paid=50.0, max_credit=100.0)
                print("  Charging (target 90%, max 60 min)...")
                elot.charging(card, drone, max_duration=60, desired_soc=90)
                print("  Battery after: " + str(round(drone.battery.soc, 1)) + "%")

            # drone leaves - free the spot for next event
            elot.reset()


    # Task 8f - save park info to norPark.txt


    print("\n" + "=" * 55)
    os.makedirs("outputs", exist_ok=True)
    norPark.toFile("outputs/norPark.txt")

    print("Creating bar chart...")

    # collect data from each eLot
    elot_labels  = []
    total_parked  = []
    total_charged = []

    for pid, space in norPark.spaces.items():
        if isinstance(space, ELot):
            elot_labels.append(pid)
            total_parked.append(sum(space.durations))
            total_charged.append(sum(space.sessions))

    # build the chart
    fig, ax = plt.subplots(figsize=(8, 5))

    x         = range(len(elot_labels))
    bar_width  = 0.35

    # left bars - total occupied time
    ax.bar(
        [i - bar_width / 2 for i in x],
        total_parked,
        width=bar_width,
        label="Total Occupied (min)",
        color="steelblue"
    )

    # right bars - total charging time
    ax.bar(
        [i + bar_width / 2 for i in x],
        total_charged,
        width=bar_width,
        label="Total Charging (min)",
        color="coral"
    )

    # axis labels, title, legend
    ax.set_xlabel("eLot ID")
    ax.set_ylabel("Duration (minutes)")
    ax.set_title("norPark - Occupied vs Charging Durations")
    ax.set_xticks(list(x))
    ax.set_xticklabels(elot_labels)
    ax.legend()

    # save to file - no window opens, works on all Mac versions
    plt.tight_layout()
    plt.savefig("outputs/chart.png", format="png", dpi=150)
    plt.close()
    print("Chart saved as outputs/chart.png")


    # Task 8h - extra statistics
    print("\n" + "=" * 55)
    print("Park Statistics")
    print("=" * 55)

    all_durations = []
    total_energy  = 0.0
    total_revenue = 0.0

    for pid, space in norPark.spaces.items():
        all_durations.extend(space.durations)
        if isinstance(space, ELot):
            for mins in space.sessions:
                cost, energy = space.station.session(mins)
                total_energy  += energy
                total_revenue += cost

    if all_durations:
        avg = sum(all_durations) / len(all_durations)
        print("  Total parking events : " + str(len(all_durations)))
        print("  Average duration     : " + str(round(avg, 1)) + " min")

    print("  Total energy given   : " + str(round(total_energy, 3)) + " kWh")
    print("  Total charging income: £" + str(round(total_revenue, 2)))
    print("\nSimulation complete!")


if __name__ == "__main__":
    main()
