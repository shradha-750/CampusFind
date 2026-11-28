CAMPUSFIND - BEGINNER-FRIENDLY EDITION | GROUP 21

RUN WITH PYTHON IDLE (Python 3.8+ with Tkinter):
1. Extract the ZIP into a new folder. Keep all seven Python files together.
2. Open sample_data.py in IDLE and press F5 to create the optional demo data.
3. Open app.py and press F5 to launch the desktop app.
4. Open test_project.py and press F5 to run the 17 automated tests.
No pip installations or Internet connection needed.

STUDY ORDER:
1. models.py - Item, LostItem, FoundItem, attributes, methods, inheritance.
2. matching.py - if/else, sets, dictionary scores, sorting, dates.
3. storage.py - JSON files, functions, list of objects, IDs, searching, recovery.
4. analytics.py - loops, counters, percentages, exact vs weighted comparison.
5. sample_data.py - list of tuples, loops, demo records.
6. app.py - Tkinter GUI, forms, buttons, tables, graphs, event callbacks, CSV.
7. test_project.py - unittest, assertions, temporary files.

DEMO: 20 reports, 12 lost, 8 found, 4 returned, 8 active lost, 4 active found,
33.3% recovery rate. Smart matching: L001 / F001 gives score 100.
Simulated records are not campus survey data. Verify ownership before recovery.
Weights: name 30, category 25, colour 20, location 15, date 10.
Same category and found date on/after lost date are required. Both reports active.
Date gets 10 points for 0-7 days. Name words must be a subset in either direction.
80+ high potential, 60-79 possible, below 60 low; only scores >=60 recommended.
Comparison: exact TP=1 FP=0 FN=2 TN=4; weighted TP=3 FP=1 FN=0 TN=3.
These are controlled simulated examples, not a real-world performance estimate.

IMPORTANT:
Keep the original project as a backup. This is a separate rewrite with the same
main features, matching rules and JSON field names. The GUI layout and charts
were simplified, and some code is longer because loops and conditions are explicit.
The Item status is now a regular attribute rather than a property.
The seed script refuses to replace an existing records.json. To start a fresh
simulation, close the app, rename the existing file to an unused backup filename,
then run sample_data.py again. To start empty, just run app.py after backing up.
Tests use temporary files. The ZIP contains no records.json or personal data.
17 backend tests passed in the development environment. All seven GUI pages
were opened in a Linux virtual display; Windows IDLE was not tested.
