CAMPUSFIND | Group 21
Campus Lost and Found Management System using Python

RUN ON WINDOWS WITH IDLE
1. Extract the ZIP (right-click > Extract All). Keep the Python files in one folder.
2. Open IDLE, choose File > Open and select sample_data.py. Press F5 (Run Module).
   This optional step creates records.json with 20 simulated reports, only if the file does not exist.
3. In IDLE choose File > Open, open app.py and press F5. The desktop window opens.
4. Use the sidebar to report, search, match and view analytics. To close, select Exit.
5. For automated tests, close the app, open test_project.py and press F5.
   Tests use temporary storage and do not change records.json.

No pip installs or Internet required. Python 3.8+ with Tkinter is needed; Tkinter is normally bundled with Windows Python/IDLE.
You can edit any .py file in IDLE or Notepad. When saving in Notepad, choose Save as type: All Files, UTF-8, and use the exact .py extension.

FILES
app.py          - Tkinter interface, input forms, tables, charts, CSV export
models.py       - Item, LostItem, FoundItem classes and input validation
storage.py      - JSON read/write, IDs, search, recovery and system management
matching.py     - weighted scoring, ranking, thresholds and exact baseline
analytics.py    - counts, recovery rate, categories, locations and labelled comparison
sample_data.py  - optional 20-record simulated dataset generator
test_project.py - 17 automated backend tests
test_results.txt - captured automated test results from development
README.txt      - this guide
screenshots/    - actual screenshots of the running Tkinter program in a Linux virtual display, using simulated data. Windows styling can differ.
records.json    - created by sample_data.py or first saved report (not pre-created).

DEMO
After generating sample data, the dashboard has 20 total reports, 12 lost, 8 found, 4 recovered lost items, 8 active lost, 4 active found and 33.3% recovery rate.
Go to Smart matching, choose L001, select F001 (score 100). Double-click to see details. Confirm recovery only for the simulated pair for this demo. Both records become recovered, and dashboard recovery becomes 5/12 = 41.7%.
Analytics > Matching performance comparison uses a separate controlled seven-pair simulated dataset. Exact: TP=1, FP=0, FN=2, TN=4. Weighted: TP=3, FP=1, FN=0, TN=3. It is not an estimate of real-world performance.

To restart with the original sample data, close the app, rename records.json to records_backup.json (choose another unused name if necessary), run sample_data.py, then app.py. To start with no data, rename records.json and just run app.py. Never delete your actual records without making a backup.

LIMITATIONS
Local single-user academic prototype. No authentication, shared online database, image matching or independent proof of ownership. Matching scores are rule-based, not probabilities. Same category and chronological dates are required; name matches if one normalized word set is a subset of the other; found date within seven days earns 10 points. Recommended score >=60. Manual verification and return required before closing both reports. All examples are simulated; do not publish actual personal information. The physical EL workshops must be completed and documented by the team.
