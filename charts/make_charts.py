import pandas as pd
import matplotlib.pyplot as plt
import os

os.makedirs("charts", exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
names = {"F9":"Frontier","OH":"PSA","B6":"JetBlue","AA":"American","G4":"Allegiant","AS":"Alaska","UA":"United",
         "YX":"Republic","WN":"Southwest","NK":"Spirit","MQ":"Envoy","OO":"SkyWest","DL":"Delta","HA":"Hawaiian"}

def save(name):
    plt.tight_layout(); plt.savefig(f"charts/{name}.png", dpi=200); plt.show()

# 1. Delays build up over the day (main finding)
h = pd.read_csv("csv/05_delays_by_hour.csv")
h = h[h["dep_hour"].between(5, 23)]          # 0-4 AM have very few flights
fig, ax1 = plt.subplots(figsize=(8, 4.5))
ax1.plot(h["dep_hour"], h["on_time_pct"], marker="o", color="#1f4e79", label="On-time arrival %")
ax1.set_xlabel("Scheduled departure hour"); ax1.set_ylabel("On-time arrival %")
ax2 = ax1.twinx()
ax2.plot(h["dep_hour"], h["late_aircraft_share_pct"], marker="s", color="#c0504d", label="Late-aircraft share of delay %")
ax2.set_ylabel("Late-aircraft share of delay %"); ax2.spines["top"].set_visible(False)
fig.legend(loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.02))
fig.subplots_adjust(bottom=0.2)
ax1.set_xticks(range(5, 24, 2))
plt.savefig("charts/01_delays_by_hour.png", dpi=200, bbox_inches="tight"); plt.show()

# 2. What causes delays
c = pd.read_csv("csv/06_delay_causes_overall.csv").iloc[0]
causes = pd.Series({"Late aircraft": c["late_aircraft_pct"], "Airline": c["airline_pct"],
                    "Air traffic system": c["air_traffic_system_pct"], "Weather": c["weather_pct"],
                    "Security": c["security_pct"]})
plt.figure(figsize=(7, 4))
bars = plt.barh(causes.index[::-1], causes.values[::-1], color="#1f4e79")
plt.bar_label(bars, fmt="%.1f%%", padding=3); plt.xlabel("Share of delay minutes (%)")
save("02_delay_causes")

# 3. Airlines: on-time rate
a = pd.read_csv("csv/02_airline_performance.csv").sort_values("on_time_pct")
a["name"] = a["reporting_airline"].map(names)
plt.figure(figsize=(7, 5))
bars = plt.barh(a["name"], a["on_time_pct"], color="#1f4e79")
plt.bar_label(bars, fmt="%.1f", padding=3); plt.xlim(60, 90); plt.xlabel("On-time arrival % (completed flights)")
save("03_airline_on_time")

# 4. Airlines: cancellation rate
a2 = a.sort_values("cancel_pct")
plt.figure(figsize=(7, 5))
bars = plt.barh(a2["name"], a2["cancel_pct"], color="#c0504d")
plt.bar_label(bars, fmt="%.2f", padding=3); plt.xlabel("Cancellation rate % (all flights)")
save("04_airline_cancellations")

# 5. Worst airports
ap = pd.read_csv("csv/03_worst_airports.csv").head(10).sort_values("on_time_departure_pct", ascending=False)
plt.figure(figsize=(7, 4.5))
bars = plt.barh(ap["origin"], ap["on_time_departure_pct"], color="#1f4e79")
plt.bar_label(bars, fmt="%.1f", padding=3); plt.xlim(60, 80); plt.xlabel("On-time departure % (airports with 5,000+ flights)")
save("05_worst_airports")

# 6. Delay causes by month
m = pd.read_csv("csv/07_delay_causes_by_month.csv")
plt.figure(figsize=(8, 4.5))
for col, label in [("avg_late_aircraft_min","Late aircraft"),("avg_airline_min","Airline"),
                   ("avg_air_traffic_min","Air traffic system"),("avg_weather_min","Weather")]:
    plt.plot(months, m[col], marker="o", label=label)
plt.ylabel("Average delay minutes per late flight"); plt.ylim(0, 38)
plt.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.1))
save("06_causes_by_month")

# 7. Cancellations by month and reason
cn = pd.read_csv("csv/08_cancellations_by_month.csv")
plt.figure(figsize=(8, 4.5))
bottom = 0
for col, label, color in [("weather","Weather","#4f81bd"),("airline","Airline","#c0504d"),
                          ("air_traffic_system","Air traffic system","#9bbb59")]:
    plt.bar(months, cn[col], bottom=bottom, label=label, color=color); bottom = bottom + cn[col]
plt.ylabel("Cancelled flights")
plt.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.1))
save("07_cancellations_by_month")

print("All charts saved in the charts folder")
