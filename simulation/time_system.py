import random
from config.settings import settings


class TimeSystem:
    def __init__(self):
        self.year = settings.starting_year
        self.month = settings.starting_month
        self.day = settings.starting_day
        self.hour = settings.starting_hour
        self.weather = self._generate_weather()

    def _generate_weather(self):
        return random.choice(settings.weather_types)

    def advance_hour(self, hours=1):
        self.hour += hours
        while self.hour >= 24:
            self.hour -= 24
            self.advance_day()
        if random.random() < 0.1:
            self.weather = self._generate_weather()

    def advance_day(self, days=1):
        self.day += days
        month_days = self._get_days_in_month(self.month, self.year)
        while self.day > month_days:
            self.day -= month_days
            self.month += 1
            if self.month > 12:
                self.month = 1
                self.year += 1
            month_days = self._get_days_in_month(self.month, self.year)

    def advance_month(self, months=1):
        self.month += months
        while self.month > 12:
            self.month -= 12
            self.year += 1
        self.day = min(self.day, self._get_days_in_month(self.month, self.year))

    def _get_days_in_month(self, month, year):
        month_days = {
            1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30,
            7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31
        }
        if month == 2 and self._is_leap_year(year):
            return 29
        return month_days[month]

    def _is_leap_year(self, year):
        if year % 400 == 0:
            return True
        if year % 100 == 0:
            return False
        if year % 4 == 0:
            return True
        return False

    def get_season(self):
        return settings.seasons.get(self.month, "春")

    def get_time_period(self):
        return settings.time_periods.get(self.hour, "清晨")

    def set_time(self, year=None, month=None, day=None, hour=None):
        if year is not None:
            self.year = year
        if month is not None:
            self.month = max(1, min(12, month))
        if day is not None:
            max_day = self._get_days_in_month(self.month, self.year)
            self.day = max(1, min(max_day, day))
        if hour is not None:
            self.hour = max(0, min(23, hour))

    def format_time(self):
        return f"{self.year}年{self.month}月{self.day}日 {self.hour:02d}:00"

    def format_time_long(self):
        return f"【{self.year}年 {self.get_season()}季 {self.month}月{self.day}日 {self.get_time_period()}】"

    def __str__(self):
        return self.format_time()