# 📸 Screenshot Guide — MultiAPI Dashboard

A step-by-step guide to capture all screenshots for your GitHub repository and InternSpark submission.

---

## 🖥 Terminal Setup (Do This First!)

### Windows Terminal / PowerShell
1. **Right-click** the title bar → **Properties**
2. Set **Width** to `120` columns, **Height** to `35` rows
3. Use a **dark background** (black or dark blue) for best contrast
4. Increase **Font Size** to `16–18` for readability in screenshots

### VS Code Terminal
1. Open VS Code terminal (`Ctrl + ~`)
2. Drag the terminal panel height to show ~30 lines
3. Dark theme is ideal

### Capture Tool
- **Windows**: Press `Win + Shift + S` (Snipping Tool) → select region
- **Alternative**: Press `PrtScn` → paste into Paint → crop & save
- Save all screenshots as `.png` in the `screenshots/` folder

---

## 📋 Screenshots to Capture (7 Total)

Follow the steps below **in order** — each builds on the previous one.

---

### Screenshot 1: `main_menu.png` — Main Menu with Banner

**Steps:**
```
cd "c:\Users\ashwa\Downloads\Antigravity IDE\Weather Dashboard API"
python main.py
```

**What to capture:** The full ASCII art banner + menu options (1-6).

**Expected output:**
```
╔══════════════════════════════════════════════════════════════╗
║   ███╗   ███╗██╗   ██╗██╗  ████████╗██╗     █████╗ ██████╗  ║
║   ...                                                        ║
║  ⚡  Weather  •  Crypto  •  News  •  All in One  ⚡           ║
╚══════════════════════════════════════════════════════════════╝

    [1] 🌤  Weather Information
    [2] ₿  Cryptocurrency Prices
    [3] 📰 Latest News
    [4] 📋 Search History
    [5] 📤 Export Results
    [6] 🚪 Exit

  ▶ Enter your choice [1-6]:
```

**Capture** the full screen showing banner + all 6 menu items.

---

### Screenshot 2: `weather_result.png` — Weather Search

**Steps:**
1. From the main menu, press `1` → Enter
2. Type `London` → Enter

**What to capture:** The full weather result panel showing:
- City & country
- Temperature, feels like
- Humidity, pressure, wind
- Sunrise, sunset
- The "Search another city?" prompt

**Try these cities for variety:**
- `London` — classic choice
- `New York` — American city
- `Tokyo` — international
- `Mumbai` — Indian city

---

### Screenshot 3: `crypto_result.png` — Cryptocurrency Data

**Steps:**
1. Say `n` to "Search another city?" to return
2. From main menu, press `2` → Enter
3. Type `bitcoin` → Enter

**What to capture:** The full crypto result showing:
- Name, symbol, rank
- Current price (in green)
- 24h/7d/30d change percentages (green/red)
- 24h high/low
- Market cap, circulating supply
- All-time high

**Try these for more screenshots:**
- `ethereum` or `eth`
- `solana` or `sol`
- `dogecoin` or `doge`

---

### Screenshot 4: `news_result.png` — News Search

**Steps:**
1. Say `n` to return to main menu
2. Press `3` → Enter
3. Type `technology` → Enter

**What to capture:** The news results showing:
- Article numbers [1] through [5]
- Headlines, sources, authors
- Published dates
- URLs

**Other good search topics:**
- `artificial intelligence`
- `sports`
- `India`
- `business`

---

### Screenshot 5: `search_history.png` — Search History

**Steps:**
1. Return to main menu
2. Press `4` → Enter

**What to capture:** The history table showing:
- Column headers (#, Date, Time, API, Query, Status)
- All your previous searches with colored status indicators
- ✓ Success entries in green
- Total searches count at bottom

> **Tip:** Do at least 3-4 searches before capturing this so the table looks full.

---

### Screenshot 6: `export_csv.png` — Export Results

**Steps:**
1. Return to main menu
2. Press `5` → Enter
3. Select the data to export (e.g., `1` for Weather)
4. Choose `1` for CSV
5. Note the file path shown

**What to capture (Part A):** The export success message in the terminal:
```
  ✓ Exported successfully!
  📁 File: c:\...\exports\weather_20260702_024500.csv
```

**What to capture (Part B):** Open the exported CSV file:
- Navigate to the `exports/` folder
- Open the `.csv` file in Excel or Notepad
- Take a screenshot showing the data in rows/columns

---

### Screenshot 7: `project_structure.png` — Folder Structure

**Steps:**
1. Open **File Explorer** → navigate to the project folder
2. Or run in terminal:
   ```
   tree /F "c:\Users\ashwa\Downloads\Antigravity IDE\Weather Dashboard API"
   ```

**What to capture:** The complete folder structure showing:
- All `.py` files
- `requirements.txt`, `README.md`, `LICENSE`, `.gitignore`
- `logs/`, `exports/`, `data/`, `screenshots/` folders

---

## 🎯 Quick Capture Sequence (All 7 in One Run)

Run through everything in a single session:

```
python main.py
```

1. **📸 Screenshot 1** — Capture the banner + menu
2. Press `1` → type `London` → **📸 Screenshot 2** — Weather result
3. Type `n` → `n` → back at menu
4. Press `2` → type `bitcoin` → **📸 Screenshot 3** — Crypto result
5. Type `n` → `n` → back at menu
6. Press `3` → type `technology` → **📸 Screenshot 4** — News results
7. Type `n` → `n` → `n` → back at menu
8. Press `4` → **📸 Screenshot 5** — Search history
9. Press Enter → back at menu
10. Press `5` → `1` (Weather) → `1` (CSV) → **📸 Screenshot 6** — Export
11. Press Enter → press `6` to exit
12. Open File Explorer → **📸 Screenshot 7** — Project structure

---

## 📁 File Naming Convention

Save screenshots with these exact names in the `screenshots/` folder:

```
screenshots/
├── main_menu.png
├── weather_result.png
├── crypto_result.png
├── news_result.png
├── search_history.png
├── export_csv.png
└── project_structure.png
```

---

## 💡 Pro Tips for Great Screenshots

| Tip | Why |
|-----|-----|
| **Use dark terminal background** | ANSI colors pop better on dark backgrounds |
| **Resize terminal to 120+ columns** | Prevents line wrapping that breaks the layout |
| **Increase font size to 16-18** | Makes text readable in GitHub README thumbnails |
| **Crop tightly** | Remove taskbar, extra whitespace — focus on the output |
| **Use real data** | Real API responses look more impressive than test data |
| **Capture full panels** | Include the decorative headers and separators |

---

## 📝 Adding Screenshots to README.md

After capturing, add them to your README like this:

```markdown
## 📸 Screenshots

### Main Menu
![Main Menu](screenshots/main_menu.png)

### Weather Result
![Weather](screenshots/weather_result.png)

### Cryptocurrency Data
![Crypto](screenshots/crypto_result.png)

### News Search
![News](screenshots/news_result.png)

### Search History
![History](screenshots/search_history.png)

### Export to CSV
![Export](screenshots/export_csv.png)
```

---

## ✅ Checklist

- [ ] Terminal resized to 120 columns, dark background
- [ ] `main_menu.png` — Banner + menu captured
- [ ] `weather_result.png` — Full weather data for a city
- [ ] `crypto_result.png` — Bitcoin/crypto price data
- [ ] `news_result.png` — 5 news articles displayed
- [ ] `search_history.png` — History table with 3+ entries
- [ ] `export_csv.png` — Export success + CSV file contents
- [ ] `project_structure.png` — Full folder tree
- [ ] All files saved in `screenshots/` folder
- [ ] README.md updated with screenshot references
