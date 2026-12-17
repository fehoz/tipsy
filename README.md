# tipsy
Enter the bill, choose a tip percentage and a head count, and tipsy tells you the tip, the total and what each person owes down to the last cent.

### In one minute

```
python3 app.py
```

Type the amount in the Bill box. The numbers below update as you type; there is no Calculate button to hunt for. Tap a preset percentage, bump the number of people, and read the Each line. Python 3.8 or newer with tkinter is required. From a release file, use `python3 tipsy.pyz`.

### The fields

**Bill** is the pre-tip amount. Dollar signs and thousands commas are tolerated, so `$1,234.50` is fine. Negative values and letters are rejected with a message under the result box.

**Tip %** takes any non-negative number, including decimals like `12.5`. An empty field is treated as zero tip. Preset buttons set it to 10, 15, 18, 20 or 25.

**People** is a whole number from 1 to 99. The spinner arrows or the keyboard can change it.

**Round total up** raises the final total to the next whole currency unit and counts the difference as extra tip. So a 47.30 bill with 20 percent would be 56.76, and with rounding on it becomes 57.00 with a tip of 9.70.

### The result block

- **Tip**, the amount added to the bill.
- **Total**, bill plus tip.
- **Each**, the total divided by the number of people.

When the total does not divide evenly, a cent or two always gets lost in naive splitting. Here the leftover cents are handed out one at a time so that the shares add up to the exact total. If that means some people pay a cent more, an extra line lists every share so there is no mystery, for example `39.33, 39.34, 39.34`. When everyone pays the same, the line stays hidden.

All arithmetic uses decimal numbers instead of binary floating point, with halves rounded up. That avoids familiar surprises like 0.1 + 0.2 not quite equalling 0.3.

### Shortcuts

| Keys | Action |
|---|---|
| Ctrl+B | Jump to the Bill box and select its contents |
| Alt+1 to Alt+5 | Set the tip to 10, 15, 18, 20 or 25 percent |
| Ctrl+= or Ctrl++ | One more person |
| Ctrl+- | One fewer person |
| Ctrl+R | Toggle rounding the total up |
| Ctrl+Shift+C | Copy a one-line summary |
| Ctrl+Q | Save and quit |

The copied summary reads like `Bill 47.30, tip 20% (9.70), total 57.00, 4 people: 14.25 each` and is ready to paste into a chat.

### Worked example

Four friends, a bill of 128.40, and a tip of 18 percent.

1. Tip is 128.40 x 0.18 = 23.112, which rounds to 23.11.
2. Total is 151.51.
3. Divided four ways that is 37.8775, so the base share is 37.88 and four of them would add up to 151.52, one cent too many.
4. tipsy takes the cent back from one person, so the shares are 37.87, 37.88, 37.88 and 37.88, and the sum is exactly 151.51.

Press Ctrl+R to switch on rounding and the total becomes 152.00, the tip 23.60, and each person pays 38.00 with nothing left over.

### Tips for use

- Put the bill field in focus with Ctrl+B whenever you start a new meal and just type the next number; the previous bill is selected, so typing replaces it.
- If your group splits unevenly, run the calculation for each sub-group separately, entering their share of the bill.
- Prefer rounding up when paying in cash and nobody wants to count coins.

### What is remembered

Your last tip percentage, head count and rounding choice are stored in `settings.json`. The bill amount is deliberately not stored, because last night's dinner is not tonight's.

| Platform | Location |
|---|---|
| Linux, macOS | `~/.config/tipsy/settings.json` |
| Windows | `%APPDATA%\tipsy\settings.json` |

The file is replaced whenever you change a value and when you quit. Bad or missing files are ignored.

### How validation works

Nothing pops up when an entry is wrong. Instead the result block shows dashes and a short red line under it explains the problem: a missing bill, a people count that is not a whole number between 1 and 99, or a bill or tip that is not a non-negative number. Fixing the field clears the message immediately. Extremely large figures are accepted, since decimals have no practical size limit, but the display is not designed for more than a few digits.

### Boundaries

- It has no notion of currency; the figures are plain numbers with two decimal places.
- No tax handling. Enter the amount you want the tip calculated on.
- Everyone pays an equal share. Unequal splitting, such as by item, is not available.
- Tip customs differ by country and by service; the presets are only a starting point.
- Rounding up works to whole units, not to the nearest five.
- The window does not show how the tip was computed beyond the percentage you entered.

### Questions

*Why does one person pay a cent more?* Because 100.01 split three ways cannot be exact. Someone has to cover the odd cent.

*Can I tip on the pre-tax amount?* Yes: enter the pre-tax figure as the bill and add tax yourself afterwards.

*Does it need internet?* No.

*Why is the people spinner capped at 99?* To keep the layout sane and the share list readable.

### Next

Itemised splitting, a per-person custom tip, and optional tax lines are the most requested ideas, though nothing is promised yet.

Licensed MIT, see LICENSE.
