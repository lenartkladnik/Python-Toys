import requests
import json
import geocoder
from geopy.geocoders import Nominatim
from io import BytesIO
from PIL import Image
import cairosvg
from cliutils import nget, Figlet, visLen
import argparse
import os
import shutil
import sys
from datetime import datetime, timezone, timedelta

geolocator = Nominatim(user_agent='weather')

parser = argparse.ArgumentParser(formatter_class=argparse.RawTextHelpFormatter)

parser.add_argument("location", nargs="?", default=None, help="The country, city or address to get the weather for. If left empty it will get the weather for the current location.")
parser.add_argument("--hide-loc", action="store_true", dest="hide_loc", help="Hide the location info.")
parser.add_argument("--maps-url", action="store_true", dest="maps_url", help="Adds a google maps url for the lat and lng.")
parser.add_argument("--no-cache", action="store_true", dest="no_cache", help="Don't cache the weather icon image.")
parser.add_argument("--ignore-cache", action="store_true", dest="ignore_cache", help="Don't grab already cached images.")
parser.add_argument("--clear-cache", action="store_true", dest="clear_cache", help="Clear the cached images.")
parser.add_argument("--small", "-s", action="store_true", help="Make the output smaller.")
args = parser.parse_args()

cache = os.path.join(os.getcwd(), "weather-cache")

if args.clear_cache:
    shutil.rmtree(cache)
    os.mkdir(cache)
    
    print("Cache cleared.")
    sys.exit(0)

if not args.no_cache:
    try:
        os.mkdir(cache)
    except:
        pass

def terminalBgColor():
    return (0, 0, 0)

def F_to_C(f: int) -> int:
    return round((f - 32) * 5/9)

wmo = {
    0: 'clear',
    1: 'partCloudy',
    2: 'prevCloudy',
    3: 'overcast',
    45: 'FG',
    48: 'FG',
    51: 'lightDZ',
    53: 'modDZ',
    55: 'heavyDZ',
    56: 'lightRASN',
    57: 'heavyRASN',
    61: 'lightDZ',
    63: 'modDZ',
    65: 'heavyDZ',
    66: 'lightRASN',
    67: 'heavyRASN',
    71: 'FG_lightSHSN',
    73: 'FG_modSHSN',
    75: 'FG_heavySHSN',
    77: 'FG_heavySHSN',
    80: 'lightDZ',
    81: 'modDZ',
    82: 'heavyDZ',
    95: 'modTS',
    96: 'modTS',
    99: 'modTS'
    }

def imageFromWMO(wmo_code: int, is_day: int) -> str:
    if os.path.exists(f"{cache}/{wmo[wmo_code]}{'' if any(i in wmo[wmo_code] for i in ['DZ', 'TS', 'RASN']) else '_day' if is_day else '_night'}.png") and not args.ignore_cache:
        resImg = Image.open(f"{cache}/{wmo[wmo_code]}{'' if any(i in wmo[wmo_code] for i in ['DZ', 'TS', 'RASN']) else '_day' if is_day else '_night'}.png")
    
    else:
        base_url = "https://vreme.arso.gov.si/app/common/images/svg/weather/"
        image_url = f"{base_url}{wmo[wmo_code]}{'' if any(i in wmo[wmo_code] for i in ['DZ', 'TS', 'RASN']) else '_day' if is_day else '_night'}.svg"
        r = requests.get(image_url)
        png = cairosvg.svg2png(bytestring=r.content)
        img = Image.open(BytesIO(png)).convert("RGBA")
        resImg = img.resize((10, 10), resample=Image.Resampling.BILINEAR)
        if not args.no_cache:
            resImg.save(f"{cache}/{wmo[wmo_code]}{'' if any(i in wmo[wmo_code] for i in ['DZ', 'TS', 'RASN']) else '_day' if is_day else '_night'}.png")

    pixels = resImg.load()
    
    imStr = ""
    for h in range(resImg.height):
        for w in range(resImg.width):
            pixel = pixels[w, h]
            r, g, b, a = pixel
            background_color = (11, 11, 11)
            w = 2
            f = " "

            if a in range(0, 42):
                imStr += f * w
                continue
                
            r = int((1 - a / 255) * background_color[0] + (a / 255) * r)
            g = int((1 - a / 255) * background_color[1] + (a / 255) * g)
            b = int((1 - a / 255) * background_color[2] + (a / 255) * b)

            imStr += f"\033[48;2;{r};{g};{b}m{f * w}\033[0m"
        
        imStr += "\n"

    return imStr

def getWeather(location) -> dict:
    lat, lng = None, None
    if not location: lat, lng = geocoder.ip('me').latlng
    else:
        loc = geolocator.geocode(location)
        if loc:
            lat, lng = loc.latitude, loc.longitude

    if lat and lng:
        extra_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lng}&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,rain,showers,snowfall,wind_speed_10m,wind_direction_10m,wind_gusts_10m,weather_code&daily=temperature_2m_max,temperature_2m_min&timezone=auto"
        current = json.loads(requests.get(extra_url).text)['current']
        wmo = current['weather_code']
        is_day = current['is_day']

        url = f'https://www.yr.no/api/v0/locations/{lat},{lng}/forecast'

        r = requests.get(url)

        if r.status_code == 200:
            data = json.loads(r.text)
            
            short_intervals = data.get("shortIntervals", [])
            day_intervals = data.get("dayIntervals", [])
            
            c = None
            smallest_diff = timedelta.max
            
            for interval in short_intervals:
                start = datetime.fromisoformat(interval["start"].replace("Z", "+00:00"))
                end = datetime.fromisoformat(interval["end"].replace("Z", "+00:00"))
                
                midpoint = start + (end - start) / 2
                
                time_diff = abs(datetime.now(timezone.utc) - midpoint)
                
                if time_diff < smallest_diff:
                    smallest_diff = time_diff
                    c = interval

        return c, day_intervals[0], (lat, lng), wmo, is_day
    
    return None

def windDirection(degrees: int) -> str:
    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    idx = round(degrees / 45) % 8

    return directions[idx]

def main():
    weather = getWeather(args.location)

    if weather:
        w, dw, loc, wmo, is_day = weather
        temp = w['temperature']['value'] # Current temperature
        rel_h_int = w['humidity']['value'] # Relative humidity as an integer
        rel_h = 'high' if rel_h_int > 80 else 'medium' if rel_h_int > 45 else 'low' # Relative humidity as a word
        wind_speed_int = w['wind']['speed'] # Wind speed as an integer
        wind_speed = 'calm' if wind_speed_int < 20 else 'moderate' if wind_speed_int < 50 else 'strong' # Wind speed as a word
        wind_direction = w['wind']['direction'] # Wind direction
        app_t = w['feelsLike']['value'] # Apparent temperature (FL)
        t_max = str(dw['temperature']['max']) # Max temperature for the day
        t_min = str(dw['temperature']['min']) # Min temperature for the day

        icon = imageFromWMO(wmo, is_day)
        t = Figlet("small").get(f"{temp}")

        if args.small:
            humidity = f'\033[38;5;244mHumidity\033[0m   {rel_h}'
            wind_speed_str = f'\033[38;5;244mWind Speed\033[0m {wind_speed} {windDirection(wind_direction)}'

            icon = '\n'.join(icon.split('\n')[:-4])
            width = visLen(max(icon.split("\n"), key=visLen))

            w = len(f"{' '*(len(max(str(t_max), str(t_min), key=len)) - 1)}{temp}˚C")
            
            t = "\n".join(map(lambda x: ' ' * 3 + x, t.split("\n")))

            max_min = f"\033[38;5;240m({str(t_max).rjust(len(max(t_min, t_max, key=len)))}°C - {str(t_min).rjust(len(max(t_min, t_max, key=len)))}°C)\033[0m"
            temps = max_min + ' '*(len(max(t.split("\n"), key=len)) - visLen(max_min)) + "\n" + t
            main = nget(nget(temps, "\033[38;5;240m° _\n\033[38;5;240m (_"), icon)
            main_arr = [list(line) for line in main.splitlines()]
            
            for c, i in enumerate(f"(FL {app_t}°C)"[::-1]):
                main_arr[5][11-c] = "\033[38;5;240m" + i + "\033[0m"

            final = '\n'.join(''.join(line) for line in main_arr)

            print(final)

        else:

            humidity = f'\033[38;5;244mHumidity\033[0m   {rel_h}'
            wind_speed_str = f'\033[38;5;244mWind Speed\033[0m {wind_speed} {windDirection(wind_direction)}'

            main = nget(nget(f"\033[38;5;240m{str(t_max).rjust(len(max(t_min, t_max, key=len)))}°C\033[0m" + '\n' * (len(t.split('\n')) - 1) + f"\033[38;5;240m{str(t_min).rjust(len(str(t_min)))}°C\033[0m", t, "\033[38;5;240m°\033[0m \033[38;5;240m_\033[0m\n\033[38;5;240m (_\033[0m", padding=2), icon, padding=4)
            height = len(icon.split("\n"))
            width = len(max(main.split("\n"), key=len))

            while len(main.split("\n")) <= height:
                main += '\n' + ' ' * width

            main_arr = [list(line) for line in main.splitlines()][:-1]

            for c, i in enumerate(f"(FL {app_t}°C)"[::-1]):
                main_arr[4][len(f"\033[38;5;240m{str(t_max).rjust(len(max(t_min, t_max, key=len)))}°C\033[0m") + len(max(t.split("\n"), key=len)) - c] = "\033[38;5;240m" + i + "\033[0m"

            main = '\n'.join(''.join(line) for line in main_arr)
            loc_info = f"Weather for {args.location if args.location else 'my location'} \033[38;5;240m(Lat: {round(loc[0], 2)}°, Lng: {round(loc[1], 2)}°){'' if not args.maps_url else f' (http://maps.google.com/maps?z=12&t=m&q=loc:{round(loc[0], 2)}+{round(loc[1], 2)})'}\033[0m\n"

            final = f"""{'' if args.hide_loc else loc_info}
{main}
{wind_speed_str}
{' ' * (visLen(wind_speed_str) - len(f'{wind_speed_int}km/h'))}\033[38;5;240m{wind_speed_int}km/h \033[0m

{humidity}
{" " * (visLen(humidity) - len(f'{rel_h_int}%'))}\033[38;5;240m{rel_h_int}% \033[0m"""
            print(final)

    else:
        print(f"Couldn't get weather data for: '{args.location}', could you be more specific about the location.")

if __name__ == '__main__':
    main()
