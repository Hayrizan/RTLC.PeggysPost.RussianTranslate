using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text.RegularExpressions;

namespace RTLC.PeggysPost
{
    // The game explicitly formats dates with CultureInfo.InvariantCulture.
    // Translate only the recognizable display representations, not stored dates.
    internal static class DateText
    {
        private static readonly CultureInfo English = CultureInfo.InvariantCulture;
        private static readonly string[] Months = { "янв.", "февр.", "мар.", "апр.", "мая", "июня", "июля", "авг.", "сент.", "окт.", "нояб.", "дек." };
        private static readonly Dictionary<string, int> MonthNumber = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase)
        {
            ["Jan"] = 1, ["Feb"] = 2, ["Mar"] = 3, ["Apr"] = 4, ["May"] = 5, ["Jun"] = 6,
            ["Jul"] = 7, ["Aug"] = 8, ["Sep"] = 9, ["Oct"] = 10, ["Nov"] = 11, ["Dec"] = 12
        };
        private static readonly Regex Date = new Regex(@"^(?<prefix>Issued:\s*)?(?<mon>Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(?<day>\d{1,2})(?:,\s*(?<year>\d{4}|'\d{2}))?$", RegexOptions.Compiled | RegexOptions.IgnoreCase);

        internal static string Translate(string value)
        {
            if (string.IsNullOrEmpty(value)) return null;
            if (MonthNumber.TryGetValue(value, out int month))
            {
                string m = Months[month - 1];
                return value == value.ToUpperInvariant() ? m.ToUpperInvariant() : m;
            }
            var match = Date.Match(value);
            if (!match.Success) return null;
            int monthNumber = MonthNumber[match.Groups["mon"].Value];
            if (!int.TryParse(match.Groups["day"].Value, NumberStyles.Integer, English, out int day)) return null;
            if (day < 1 || day > DateTime.DaysInMonth(2000, monthNumber)) return null;
            string year = match.Groups["year"].Value;
            string output = day + " " + Months[monthNumber - 1];
            // Keep the display date compact: the game's fixed-width labels
            // were designed for "Aug 01, 1972" rather than longer locale dates.
            if (!string.IsNullOrEmpty(year)) output += year[0] == '\'' ? " '" + year.Substring(1) : " " + year;
            if (match.Groups["prefix"].Success) output = "Выдано: " + output;
            return output;
        }
    }
}
