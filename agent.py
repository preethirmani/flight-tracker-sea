import json
import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("AVIATIONSTACK_API_KEY")
AIRPORT = "SEA"
CHECK_INTERVAL = 60

def fetch_departures():
    url = "https://api.aviationstack.com/v1/flights"
    params = {
        "access_key" : API_KEY,
        "dep_iata" : AIRPORT,
        "flight_status" : "active"
    }
    print('Fetch Departures')
    response = requests.get(url, params=params)
    print('response', response)
    return response.json()

def find_specific_flight(flights, flight_number):
    for flight in flights:
        iata = flight.get('flight', {}).get('iata', '')
        if iata.upper() == flight_number.upper():
            return flight
    return None
            
def check_for_delays(flights):
    delayed = []
    for flight in flights:
        departure = flight.get("departure", {})
        delay = departure.get("delay")
        if delay and int(delay) > 0:
            delayed.append({
                "flight": flight.get("flight", {}).get("iata", "Unknown"),
                "destination": flight.get("arrival", {}).get("airport", "Unknown"),
                "delay_minutes": delay,
                "scheduled": departure.get("scheduled", "N/A")
            })
    return delayed

def print_all_departures(flights):
    print(f"\n{'='*55}")
    print(f"Type of flights", type(flights))
    print(f"\n{'='*55}")
    
    for f in flights:
        iata = f.get('flight',{}).get('iata', 'N/A')
        dest = f.get('arrival', {}).get('airport', 'N/A')
        status = f.get('flight_status', 'unknown').upper()
        delay = f.get('departure',{}).get('delay', 0) or 0
        delay_str = f" ⚠️ {delay} min delay " if int(delay) > 0 else ""
        print(f" {iata:<10} -> {dest:<30} [{status}]{delay_str}")
        

def run_agent():
    print("🛫 Seattle Flight Tracker Agent starting...")
    print(f"   Monitoring: {AIRPORT} | Refresh: every {CHECK_INTERVAL}s")

    track = input("\nEnter a flight number to track (or press Enter to skip): ").strip()

    while True:
        try:
            print("\n🔄 Fetching live data...")
            data = fetch_departures()
            flights = data.get("data", [])

            if not flights:
                print("No active flights found or API limit reached.")
            else:
                # Show all departures
                print_all_departures(flights)

                # Check for delays
                delayed = check_for_delays(flights)
                if delayed:
                    print(f"\n🚨 DELAY ALERTS ({len(delayed)} flights delayed):")
                    for d in delayed:
                        print(f"   {d['flight']} → {d['destination']} | {d['delay_minutes']} min late | Scheduled: {d['scheduled']}")

                # Track specific flight
                if track:
                    result = find_specific_flight(flights, track)
                    if result:
                        dep = result.get("departure", {})
                        arr = result.get("arrival", {})
                        print(f"\n📍 Tracking {track.upper()}:")
                        print(f"   Status    : {result.get('flight_status','').upper()}")
                        print(f"   To        : {arr.get('airport','N/A')}")
                        print(f"   Scheduled : {dep.get('scheduled','N/A')}")
                        print(f"   Estimated : {dep.get('estimated','N/A')}")
                        print(f"   Delay     : {dep.get('delay', 0) or 0} minutes")
                    else:
                        print(f"\n📍 {track.upper()} not found in current active flights.")

            print(f"\n⏳ Next check in {CHECK_INTERVAL} seconds... (Ctrl+C to stop)")
            time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            print("\n\n✅ Agent stopped. Goodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(CHECK_INTERVAL)
            
if __name__ == "__main__":
    run_agent()