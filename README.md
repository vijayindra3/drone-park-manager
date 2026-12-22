# Drone Park Manager

A Python system for running a drone park: it parks drones, charges their batteries and takes payment by prepaid card. It includes a simulator and a desktop window that shows every space.

![The window lists each parking space with its status in colour](docs/window.png)

## Features

- **Parking:** checks that a space is free and that the drone fits, turning it 90° if needed
- **Charging:** works out the time, energy and cost, then checks the card's credit and the battery's voltage before starting
- **Prepaid cards:** credit can never go below zero or above the card's limit
- **Park management:** gives each space an ID, reuses freed IDs and limits the number of chargers
- **Simulator:** runs parking and charging events, then saves a report and a chart
- **Desktop window:** filters spaces by type and shows a summary and the chart

## How it fits together

```mermaid
classDiagram
    Spot <|-- ELot
    Park o-- Spot
    ELot --> Station
    Drone *-- Battery
    ELot ..> Card : takes payment
    ELot ..> Drone : charges
```

An `ELot` is a parking space with a charger. It inherits its parking rules from `Spot` and adds reservations and charging.

## Setup

You need Python 3.10 or newer. Run all commands from the project folder.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Run it

```bash
python -m drone_park.simulator   # run the simulation; results go to outputs/
python -m drone_park.gui         # open the window
pytest                           # run the tests
```

Run the simulator first if you want to use the window's **Show Chart** button. Parking times are random, so the results change each time.

![Bar chart of parking and charging time for each charger](docs/chart.png)

## Project structure

```text
src/drone_park/
  battery.py, drone.py    Drones and their batteries
  spot.py, elot.py        Spaces without and with a charger
  station.py, card.py     Charging costs and payment
  park.py                 The park and its report
  simulator.py            Simulation, chart and statistics
  gui.py                  Desktop window
tests/                    Automated tests
```

## Limitations

- The window shows sample data. It is not connected to the simulator's park.
- Data is kept in memory, so nothing is saved between runs except the report and chart.

## About

Built by two students as Python coursework at the University of East Anglia, 2026.

- **Vijayindra H P:** cards, stations, charging spaces and the simulator
- **Project partner:** batteries, drones, parking spaces and the park
- **Together:** the desktop window
