COSMIC SOUNDSCAPES — PYCHARM SETUP

WHAT YOU NEED
- Python 3.10 or newer
- PyCharm
- Internet connection for installing packages and loading Google Fonts
- A browser (Chrome, Firefox, Edge, or Safari)

PROJECT FILES
app.py                  Flask website server
sound_generator.py      Scientific-data display and audio sonification
requirements.txt        Python package list
templates/index.html    Website page
static/style.css        Immersive visual design
static/script.js        Object selection, audio playback and animations

RUN LOCALLY IN PYCHARM
1. Extract cosmic_soundscapes.zip to a folder.
2. Open PyCharm.
3. Choose File > Open and select the extracted cosmic_soundscapes folder.
4. If PyCharm asks to create/select a Python interpreter, create a new virtual environment.
5. Open the Terminal panel at the bottom of PyCharm.
6. Install dependencies:
       python -m pip install -r requirements.txt
   On some Windows installations, use:
       py -m pip install -r requirements.txt
7. Open app.py.
8. Right-click app.py and choose Run 'app'.
9. In the Run window, wait for the Flask message saying it is running.
10. Open this address in your browser:
       http://127.0.0.1:5000

HOW TO USE
- Choose an object from the left-hand list.
- Read its characteristics and notes.
- Click "Generate & play".
- Click "Stop" whenever you want to stop the sound.
- The website creates audio in memory and streams it to your browser; it does not need to save a WAV file.

IMPORTANT SCIENCE NOTES
- This project is an artistic sonification, not a recording of sounds in space.
- NASA's Planetary Fact Sheet is the source for many planetary reference values:
  https://nssdc.gsfc.nasa.gov/planetary/factsheet/
- The fact sheet does not provide every atmospheric composition percentage. The composition entries are approximate representative values and should be checked against NASA mission/reference pages before use in formal scientific work.
- Giant planets have no ordinary solid surface, so a surface pressure value is not supplied here.
- Mercury has an extremely tenuous exosphere; its pressure entry is only an approximate near-surface proxy.
- Venus and Mars do not have global intrinsic magnetic fields. Mars does have local crustal magnetic regions.
- White dwarf and black hole values are illustrative model inputs, not NASA measurements for a named object.
- A black hole itself has no ordinary atmosphere or solid surface. The black-hole sound uses properties of its surrounding accretion environment.

PUBLIC DEPLOYMENT
This project is configured for local development. Do not deploy Flask's built-in debug server publicly.
For a public website:
1. Put the project in a Git repository.
2. Choose a Python-capable host such as Render, Railway, or another WSGI hosting provider.
3. Configure the build/install command:
       pip install -r requirements.txt
4. Configure the start command:
       gunicorn app:app
5. Add gunicorn to requirements.txt before deploying.
6. Set debug off in production and use the host's assigned PORT.
7. Test the site on a phone and desktop.

For production, update the final app.py run configuration as recommended by your hosting provider. The included app.py is intended for local development.
