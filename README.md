# timewarrior-weekly
Timewarrior extension to report total time per week

Weeks start at midnight on Saturday in the system's local time zone.
Reported hours are elapsed time, including across daylight saving changes.
To report in another time zone on Unix, set `TZ` when running the report,
for example `TZ=America/New_York python3 weekly.py export.txt`.
