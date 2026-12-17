"""Use the Samsung power_supply sysfs values without the Health HAL fallback."""
from pathlib import Path
import sys

source = Path(sys.argv[1])
code = source.read_text()
start = code.index("#ifdef TW_USE_LEGACY_BATTERY_SERVICES", code.index("auto monitorBatteryInBackground"))
end = code.index('DataManager::SetValue("tw_battery_charge"', start)
assert 'GetBatteryInfo()' in code[start:end]
code = code[:start] + r'''            lastVal = -1;
            charging = ' ';
            FILE *cap = fopen("/sys/class/power_supply/battery/capacity", "r");
            if (cap) {
                int percent;
                if (fscanf(cap, "%d", &percent) == 1 && percent >= 0 && percent <= 100)
                    lastVal = percent;
                fclose(cap);
            }
            FILE *status = fopen("/sys/class/power_supply/battery/status", "r");
            if (status) {
                char state[32] = {};
                if (fscanf(status, "%31s", state) == 1 && std::string(state) == "Charging")
                    charging = '+';
                fclose(status);
            }
            value = lastVal < 0 ? "--" : std::to_string(lastVal);
            ''' + code[end:]
source.write_text(code)
