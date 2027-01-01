from pyscript import document, when

LETTERS = "CDEFGAB"
NATURAL = [0, 2, 4, 5, 7, 9, 11]
STEPS = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10]}
TONICS = {"major": "C Db D Eb E F F# G Ab A Bb B",
          "minor": "C C# D Eb E F F# G G# A Bb B"}
TUNINGS = {"Guitar": [4, 9, 2, 7, 11, 4], "Ukulele": [7, 0, 4, 9], "Mandolin": [7, 2, 9, 4]}
WIDTHS = {"Guitar": [6, 5, 4, 3, 2, 1.5], "Ukulele": [2.5, 4, 3, 1.5], "Mandolin": [5, 4, 2.5, 1.5]}

def pitch(name):
    return (NATURAL[LETTERS.index(name[0])] + name.count("#") - name.count("b")) % 12

def scale(tonic, mode):
    """Return {pitch number: correctly spelled note name}, in scale order."""
    notes = []
    for i, step in enumerate(STEPS[mode]):
        letter = (LETTERS.index(tonic[0]) + i) % 7
        target = (pitch(tonic) + step) % 12
        diff = (target - NATURAL[letter] + 6) % 12 - 6
        acc = "#" * diff if diff > 0 else "b" * -diff
        notes.append((target, LETTERS[letter] + acc))
    return notes

def shape(tuning, chord):
    """Find an easy fingering in the first four frets (-1 means don't play)."""
    best = [None, -999]
    def search(frets):
        if len(frets) < len(tuning):
            options = [0, 1, 2, 3, 4]
            if len(tuning) == 6 and all(f == -1 for f in frets):
                options.append(-1)
            for f in options:
                search(frets + [f])
            return
        played = [(tuning[i] + f) % 12 for i, f in enumerate(frets) if f >= 0]
        if set(played) != set(chord):
            return
        fretted = [f for f in frets if f > 0]
        if len(fretted) > 4 or (fretted and max(fretted) - min(fretted) > 3):
            return
        score = len(played) * 10 - sum(fretted) - len(fretted)
        if len(tuning) == 6 and played[0] == chord[0]:
            score += 30
        if score > best[1]:
            best[0], best[1] = frets, score
    search([])
    return best[0]

def piano(names):
    white, black = "", ""
    for i in range(7):
        p = NATURAL[i % 7]
        x = i * 30
        white += f'<rect x="{x}" y="0" width="30" height="130" fill="{"#fb3" if p in names else "white"}" stroke="black"/>'
        if p in names:
            white += f'<text x="{x+15}" y="120" text-anchor="middle" font-size="13">{names[p]}</text>'
        if i % 7 not in (2, 6):
            b = p + 1
            black += f'<rect x="{x+20}" y="0" width="20" height="80" fill="{"#c60" if b in names else "black"}" stroke="black"/>'
            if b in names:
                black += f'<text x="{x+30}" y="70" text-anchor="middle" font-size="11" fill="white">{names[b]}</text>'
    return f'<svg viewBox="-1 -1 212 132">{white}{black}</svg>'

def fretboard(tuning, dots, muted=()):
    name = [n for n in TUNINGS if TUNINGS[n] == tuning][0]
    top = {"Guitar": 5, "Ukulele": 4, "Mandolin": 7}[name]
    width = (len(tuning) - 1) * 40
    bottom = 30 + top * 50
    svg = ""
    for s in range(len(tuning)):
        thick = WIDTHS[name][s]
        svg += f'<line x1="{s*40}" y1="30" x2="{s*40}" y2="{bottom}" stroke="currentColor" stroke-width="{thick}"/>'
        if s in muted:
            svg += f'<text x="{s*40}" y="18" text-anchor="middle" fill="currentColor">x</text>'
    for f in range(top + 1):
        svg += f'<line x1="0" y1="{30+f*50}" x2="{width}" y2="{30+f*50}" stroke="currentColor" stroke-width="{10 if f == 0 else 1}" stroke-linecap="round"/>'
        svg += f'<line x1="-6" y1="30" x2="{width+6}" y2="30" stroke="currentColor" stroke-width="14" stroke-linecap="round"/>'
    for s, f, name in dots:
        y = 15 if f == 0 else 5 + f * 50
        colour = "#c60" if f == 0 else "#fb3"
        svg += f'<circle cx="{s*40}" cy="{y}" r="13" fill="{colour}"/><text x="{s*40}" y="{y+5}" text-anchor="middle" font-size="13" fill="black">{name}</text>'
    return f'<svg viewBox="-20 0 {width+40} {bottom+10}">{svg}</svg>'

@when("change", "select")
def draw(event=None):
    tonic, mode = document.querySelector("#key").value.split()
    inst = document.querySelector("#inst").value
    notes = scale(tonic, mode)
    if document.querySelector("#view").value == "chord":
        notes = [notes[0], notes[2], notes[4]]
        title = f"{tonic} {mode} chord"
    else:
        title = f"Notes in {tonic} {mode}"
    names = dict(notes)
    text = " ".join(n for _, n in notes)
    if inst == "Piano":
        picture = piano(names)
    else:
        tuning = TUNINGS[inst]
        if len(notes) == 3:
            frets = shape(tuning, [p for p, _ in notes])
            if frets:
                dots = [(s, f, names[(tuning[s] + f) % 12]) for s, f in enumerate(frets) if f >= 0]
                picture = fretboard(tuning, dots, [s for s, f in enumerate(frets) if f < 0])
            else:
                picture = "<p>No easy shape in the first four frets.</p>"
        else:
            dots = [(s, f, names[(o + f) % 12]) for s, o in enumerate(tuning) for f in range({"Guitar": 6, "Ukulele": 5, "Mandolin": 8}[inst]) if (o + f) % 12 in names]
            picture = fretboard(tuning, dots)
    document.querySelector("#out").innerHTML = f"<h2>{title}</h2><p>{text}</p>{picture}"

options = ""
for m in STEPS:
    suffix = "m" if m == "minor" else ""
    for t in TONICS[m].split():
        options += f'<option value="{t} {m}">{t}{suffix}</option>'
document.querySelector("#key").innerHTML = options
draw()
