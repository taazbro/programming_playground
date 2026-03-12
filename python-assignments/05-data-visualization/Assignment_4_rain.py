# Assignment: Rainfall 
# Name: Tanjim Ahmed Al Zabeer

from pathlib import Path

import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent

# Creating Function to read rainfall data from the file. 

def read_data(filename):
    file_path = BASE_DIR / filename
    with file_path.open("r", encoding="utf-8") as file:
        lines = file.readlines()

    city = "Unknown"
    data = []
    for index, line in enumerate(lines):
        parts = line.strip().split()
        if len(parts) < 2:
            continue
        if index == 0:
            city = parts[0]
        try:
            number = float(parts[1])
            data.append(number)
        except ValueError:
            continue
    return city, data

# creating Function to create line plot to diffrence between both data sets , Let's go

def plot_comparison(data1, data2):
    item_count = min(len(data1), len(data2))
    x = list(range(1, item_count + 1))
    plt.figure()
    plt.plot(x, data1[:item_count], color="blue", label="Set 1")
    plt.plot(x, data2[:item_count], color="red", label="Set 2")
    plt.xlabel("Year")
    plt.ylabel("Rainfall (inches)")
    plt.title("Comparison of Rainfall Data")
    plt.legend()
    plt.savefig(BASE_DIR / "comparison_plot.png")
    plt.close()

# Creating Function to plot single dataset with maximun and minimum showed

def plot_with_extremes(data, name, line_color):
    x = list(range(1, len(data)+1))
    max_value = max(data)
    min_value = min(data)
    max_index = data.index(max_value)
    min_index = data.index(min_value)

    plt.figure()
    plt.plot(x, data, color=line_color)
    plt.scatter([max_index+1], [max_value], color="green", label="Max")
    plt.scatter([min_index+1], [min_value], color="purple", label="Min")
    plt.xlabel("Year")
    plt.ylabel("Rainfall (inches)")
    plt.title(name + " Rainfall")
    plt.legend()
    plt.savefig(BASE_DIR / f"{name}_extremes.png")
    plt.close()

# Creating Function to draw bar chart for average rainfall , rainy rainy

def plot_average_bar(data1, data2):
    avg1 = sum(data1) / len(data1)
    avg2 = sum(data2) / len(data2)

    plt.figure()
    plt.bar(["Set1", "Set2"], [avg1, avg2], color=["blue", "red"])
    plt.ylabel("Avg Rainfall (inches)")
    plt.title("Average Rainfall of Two Sets")
    plt.savefig(BASE_DIR / "average_comparison.png")
    plt.close()

# We are going to start the main program here

def main():
    city1, set1 = read_data("rainfallISet1.txt")
    city2, set2 = read_data("rainfallSet2.txt")

    if not set1 or not set2:
        print("Rainfall data is missing or invalid.")
        return

    print("City Name from Set 1:", city1)
    print("City Name from Set 2:", city2)

    plot_comparison(set1, set2)
    plot_with_extremes(set1, "Set1", "blue")
    plot_with_extremes(set2, "Set2", "red")
    plot_average_bar(set1, set2)


if __name__ == "__main__":
    main()
