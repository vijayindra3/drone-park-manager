"""A window that shows the spaces in the park."""

import tkinter as tk

from drone_park.battery import Battery
from drone_park.drone import Drone
from drone_park.spot import Spot
from drone_park.station import Station
from drone_park.elot import ELot
from drone_park.park import Park


def build_norpark():
    """
    Builds a demo norPark so the GUI has something to display on launch.
    """
    # 4 stations
    station_A = Station(0.25, 0.5, (14.0, 26.0))
    station_B = Station(0.30, 0.8, (20.0, 30.0))
    station_C = Station(0.40, 1.2, (22.0, 50.0))
    station_D = Station(0.50, 2.0, (40.0, 60.0))

    # 6 stalls
    stalls = [Spot((1.2, 1.0)), Spot((1.2, 1.0)), Spot((1.5, 1.2)),
              Spot((1.5, 1.2)), Spot((1.0, 0.8)), Spot((1.0, 0.8))]

    # 4 eLots
    elot_A = ELot((1.2, 1.0), station_A)
    elot_B = ELot((1.2, 1.0), station_B)
    elot_C = ELot((1.5, 1.2), station_C)
    elot_D = ELot((1.5, 1.2), station_D)
    elots = [elot_A, elot_B, elot_C, elot_D]

    # park a drone in elot_A to make it occupied (demo data)
    bat1 = Battery(0.5, 22.2, 40)
    drone1 = Drone("DJI Mavic 3", bat1, "G-DJI1")
    drone1.size = (0.5, 0.4)
    elot_A.parking(drone1, 75)

    # reserve elot_C as a demo
    elot_C.update("Reserved")

    # build the park
    park = Park("norPark")
    park.add(stalls + elots)
    return park


class DroneParkApp:
    """
    Main GUI window for the DronePark management system - using tkinter.
    """

    def __init__(self, root, park):

        self.root = root
        self.park = park

        # window settings
        self.root.title("DronePark Management")
        self.root.geometry("680x620")
        self.root.configure(bg="#F0F4F8")

        # --- welcome label at the top ---
        welcome = tk.Label(
            root,
            text=f"Welcome to {self.park.name}",
            font=("Arial", 16, "bold"),
            bg="#1A73E8",
            fg="white",
            pady=12
        )
        welcome.pack(fill=tk.X)

        # --- total spaces info ---
        total = len(self.park.spaces)
        info = tk.Label(
            root,
            text=f"There are {total} spots in the drone park.",
            font=("Arial", 11),
            bg="#F0F4F8",
            fg="#333333",
            pady=6
        )
        info.pack()

        # --- checkboxes for filtering ---
        self.show_stalls = tk.BooleanVar(value=True)
        self.show_elots  = tk.BooleanVar(value=True)

        checkbox_row = tk.Frame(root, bg="#F0F4F8")
        checkbox_row.pack(pady=5)

        tk.Checkbutton(
            checkbox_row,
            text="Show Stalls",
            variable=self.show_stalls,
            command=self.display_selected,  # runs when ticked/unticked
            bg="#F0F4F8",
            font=("Arial", 11)
        ).pack(side=tk.LEFT, padx=20)

        tk.Checkbutton(
            checkbox_row,
            text="Show eLots",
            variable=self.show_elots,
            command=self.display_selected,
            bg="#F0F4F8",
            font=("Arial", 11)
        ).pack(side=tk.LEFT, padx=20)

        # --- extra buttons (Task 9c) ---
        button_row = tk.Frame(root, bg="#F0F4F8")
        button_row.pack(pady=6)

        tk.Button(
            button_row, text="Park Summary",
            command=self.show_summary,
            bg="#34A853", fg="white",
            font=("Arial", 10), padx=8, pady=3
        ).pack(side=tk.LEFT, padx=6)

        tk.Button(
            button_row, text="Show Chart",
            command=self.show_chart,
            bg="#FBBC04", fg="black",
            font=("Arial", 10), padx=8, pady=3
        ).pack(side=tk.LEFT, padx=6)

        tk.Button(
            button_row, text="Reset View",
            command=self.reset_view,
            bg="#EA4335", fg="white",
            font=("Arial", 10), padx=8, pady=3
        ).pack(side=tk.LEFT, padx=6)

        # --- text area for showing results ---
        text_frame = tk.Frame(root, bg="#F0F4F8")
        text_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=6)

        self.text_area = tk.Text(
            text_frame,
            height=16,
            font=("Courier", 10),
            bg="white",
            fg="#222222",
            relief=tk.SUNKEN,
            borderwidth=2
        )
        self.text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # scrollbar next to the text area
        scrollbar = tk.Scrollbar(text_frame, command=self.text_area.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_area.config(yscrollcommand=scrollbar.set)

        # colour tags for status (Task 9c extra)
        self.text_area.tag_config("available", foreground="green")
        self.text_area.tag_config("occupied",  foreground="red")
        self.text_area.tag_config("reserved",  foreground="orange")
        self.text_area.tag_config("header",    foreground="blue",
                                  font=("Courier", 10, "bold"))

        # area for the chart image (hidden until Show Chart is clicked)
        self.chart_label = tk.Label(root, bg="#F0F4F8")
        self.chart_label.pack()

        # show the spaces straight away when the app opens
        self.display_selected()

    def display_selected(self):
        """
        Shows spaces for the ticked type(s). Refreshes on every checkbox change.

        Task 9b requirement: show IDs and statuses of selected types.
        If nothing is selected show 'No spots are selected!'
        """
        self.clear_text()

        want_stalls = self.show_stalls.get()
        want_elots  = self.show_elots.get()

        # if nothing is ticked
        if not want_stalls and not want_elots:
            self.text_area.insert(tk.END, "No spots are selected!\n")
            return

        # column headers
        self.text_area.insert(
            tk.END,
            f"{'ID':<8} {'Type':<8} {'Status':<12} {'Size'}\n",
            "header"
        )
        self.text_area.insert(tk.END, "-" * 44 + "\n")

        # loop through all spaces and show matching ones
        for pid, space in self.park.spaces.items():
            is_elot = isinstance(space, ELot)

            # skip if this type is not selected
            if is_elot and not want_elots:
                continue
            if not is_elot and not want_stalls:
                continue

            kind   = "eLot" if is_elot else "stall"
            status = space.status
            size   = f"{space.size[0]}m x {space.size[1]}m"

            line = f"{pid:<8} {kind:<8} {status:<12} {size}\n"

            # choose colour based on status
            if status == "Available":
                tag = "available"
            elif status == "Occupied":
                tag = "occupied"
            else:
                tag = "reserved"

            self.text_area.insert(tk.END, line, tag)

    def show_summary(self):
        """
        Task 9c extra feature 1.
        Shows a summary: total spaces, how many of each type, free eLots.
        """
        self.clear_text()

        total  = len(self.park.spaces)
        stalls = sum(1 for s in self.park.spaces.values() if not isinstance(s, ELot))
        elots  = sum(1 for s in self.park.spaces.values() if isinstance(s, ELot))
        free   = self.park.numFreeLots()

        self.text_area.insert(tk.END, f"=== {self.park.name} Summary ===\n\n")
        self.text_area.insert(tk.END, f"  Total spaces  : {total}\n")
        self.text_area.insert(tk.END, f"  Stalls        : {stalls}\n")
        self.text_area.insert(tk.END, f"  eLots         : {elots}\n")
        self.text_area.insert(tk.END, f"  Free eLots    : {free}\n\n")
        self.text_area.insert(tk.END, "  Status of each space:\n")

        for pid, space in self.park.spaces.items():
            status = space.status
            tag = ("available" if status == "Available"
                   else "occupied" if status == "Occupied"
                   else "reserved")
            self.text_area.insert(tk.END, f"    {pid}: {status}\n", tag)

    def show_chart(self):
        """
        Task 9c extra feature 2.
        Loads outputs/chart.png (created by simulator.py) and shows it in the window.
        """
        self.clear_text()
        try:
            img = tk.PhotoImage(file="outputs/chart.png").subsample(2)  # half size, to fit
            self.chart_label.config(image=img)
            self.text_area.config(height=2)   # make room for the chart
            self.chart_label.image = img   # keep reference or image disappears
            self.text_area.insert(tk.END, "Chart loaded from outputs/chart.png\n")
        except Exception as e:
            self.text_area.insert(
                tk.END,
                f"Could not load chart: {e}\n"
                "Please run the simulator first to create outputs/chart.png.\n"
            )

    def reset_view(self):
        """
        Task 9c extra feature 3.
        Clears the text area and hides any chart.
        """
        self.clear_text()
        self.chart_label.config(image="")
        self.text_area.insert(
            tk.END,
            "Display cleared.\nUse the checkboxes or buttons above.\n"
        )

    def clear_text(self):
        """
        Deletes everything from start (1.0) to end, and hides any chart
        """
        self.chart_label.config(image="")
        self.text_area.config(height=16)
        self.text_area.delete("1.0", tk.END)


def main():
    # build the park with demo data
    norPark = build_norpark()

    # create the main window
    root = tk.Tk()

    # build all the widgets inside the window
    app = DroneParkApp(root, norPark)

    # start the GUI - this keeps the window open until the user closes it
    root.mainloop()


if __name__ == "__main__":
    main()
