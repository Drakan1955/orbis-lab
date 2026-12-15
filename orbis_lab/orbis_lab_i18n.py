# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Drakan
"""Italian translation of the interface (bpy.app.translations).

Names, labels and enum items use the add-on's own context CTX; tooltips are
looked up by Blender in the default context "*", so descriptions go there.
"""

import bpy

CTX = "OrbisLab"


def T(msg):
    """Translate a dynamic interface message (formatted afterwards)."""
    return bpy.app.translations.pgettext_iface(msg, CTX)


_UI = {
    # panel, boxes, buttons
    "Orbis Lab": "Orbis Lab",
    "Select an Orbis Lab object": "Selezionare un oggetto Orbis Lab",
    "Add Orbis Lab": "Aggiungi Orbis Lab",
    "Exit Edit Mode to regenerate": "Uscire dall'Edit Mode per rigenerare",
    "Catalog": "Catalogo",
    "Live": "In tempo reale",
    "Build": "Costruisci",
    "Rebuild": "Ricostruisci",
    "Real time paused: press Build": "Tempo reale sospeso: premere Costruisci",
    "Shape": "Forma",
    "Windows": "Finestre",
    "Surface": "Superficie",
    "Body": "Corpo",
    "Layers": "Strati",
    "Form": "Proporzioni",
    "Detail": "Dettaglio",
    "Info": "Info",
    "Freeze": "Congela",
    "Settings cannot be animated in this version": "In questa versione i parametri non si possono animare",
    "Values of the last build": "Valori dell'ultima costruzione",
    "Apply Form": "Applica forma",
    # properties
    "Base": "Base",
    "Size": "Dimensione",
    "Windows On": "Finestre su",
    "Window Size": "Grandezza finestre",
    "Roundness": "Rotondità",
    "Star": "Stella",
    "Twist": "Torsione",
    "Inflate": "Gonfiaggio",
    "Facet Depth": "Profondità facce",
    "Inner Radius": "Raggio interno",
    "Wall Bulge": "Curvatura pareti",
    "Sheet Thickness": "Spessore lamina",
    "Layer Gap": "Distanza strati",
    "Layer Turn": "Rotazione strati",
    "Alternate Twist": "Torsione alternata",
    "Stretch": "Allungamento",
    "Outline Segments": "Segmenti contorno",
    "Rings": "Anelli",
    "Smooth Shading": "Ombreggiatura liscia",
    "Live Limit": "Limite tempo reale",
    "Hard Limit": "Limite massimo",
    # enum items
    "Tetrahedron": "Tetraedro",
    "Octahedron": "Ottaedro",
    "Cube": "Cubo",
    "Icosahedron": "Icosaedro",
    "Dodecahedron": "Dodecaedro",
    "None": "Nessuna",
    "Faces": "Facce",
    "Vertices": "Vertici",
    "Sheet": "Lamina",
    "Shell": "Guscio",
    # catalog groups
    "Sheets": "Lamine",
    "Flat Shells": "Gusci piani",
    "Spherical Shells": "Gusci sferici",
    "Sculptural": "Scultoree",
    # info lines
    "Too many vertices (%d): lower Outline Segments, Rings or Layers":
        "Troppi vertici (%d): ridurre Segmenti contorno, Anelli o Strati",
    "Vertices: %d   Faces: %d": "Vertici: %d   Facce: %d",
    "Windows: %d": "Finestre: %d",
    "Windows fill the whole surface: nothing is left": "Le finestre occupano tutta la superficie: non resta nulla",
    "Closed surface: yes": "Superficie chiusa: sì",
    "Genus: %d (expected %d)": "Genere: %d (atteso %d)",
    "Genus: %d": "Genere: %d",
    "Open surface: %d border edges": "Superficie aperta: %d spigoli di bordo",
    "Non-manifold edges: %d": "Spigoli non-manifold: %d",
    "Windows touch: the mesh is not manifold at the contacts":
        "Le finestre si toccano: la mesh non è manifold nei punti di contatto",
    "Shell: Window Size limited to 0.98": "Guscio: Grandezza finestre limitata a 0,98",
    "Layers may interpenetrate: %s": "Gli strati possono compenetrarsi: %s",
    "Mesh edited by hand: rebuilding will overwrite it": "Mesh modificata a mano: ricostruire la sovrascrive",
    "Shape too large for real time: press Build": "Forma troppo grande per il tempo reale: premere Costruisci",
    "Too many vertices: lower Outline Segments, Rings or Layers":
        "Troppi vertici: ridurre Segmenti contorno, Anelli o Strati",
    "Build cancelled: the mesh is unchanged": "Costruzione annullata: la mesh è rimasta com'era",
    "Build failed: %s": "Costruzione non riuscita: %s",
}

_TIPS = {
    "Add an Orbis Lab shape from the catalog": "Aggiungere una forma Orbis Lab dal catalogo",
    "Set all the settings of the active Orbis Lab object to a form of the catalog":
        "Impostare tutti i parametri dell'oggetto Orbis Lab attivo su una forma del catalogo",
    "Build the shape now; large shapes are built in steps, Esc cancels":
        "Costruire subito la forma; quelle grandi vengono costruite a passi, Esc annulla",
    "Detach the settings: the object becomes an ordinary mesh (the OrbisLab Solidify modifier stays in the stack)":
        "Staccare i parametri: l'oggetto diventa una mesh normale (il modificatore OrbisLab Solidify resta nella pila)",
    "Rebuild the shape in real time while the settings change":
        "Ricostruire la forma in tempo reale mentre cambiano i parametri",
    "The solid the pattern starts from": "Il solido da cui parte il disegno",
    "Radius of the sphere that contains the shape": "Raggio della sfera che contiene la forma",
    "Where the windows open": "Dove si aprono le finestre",
    "How large the windows are: at 1 neighbouring windows touch (Shell stops at 0.98)":
        "Quanto sono grandi le finestre: a 1 quelle vicine si toccano (con Guscio il massimo è 0,98)",
    "Shape of the windows: 0 polygon, 1 circle": "Forma delle finestre: 0 poligono, 1 cerchio",
    "Bends the sides of the windows: positive inwards (star), negative outwards":
        "Piega i lati delle finestre: positivo verso l'interno (stella), negativo verso l'esterno",
    "Turns every window into a pinwheel; the sign sets the direction":
        "Trasforma ogni finestra in una girandola; il segno decide il verso",
    "0 keeps the flat faces of the solid, 1 turns them into a perfect sphere":
        "0 mantiene le facce piane del solido, 1 le porta su una sfera perfetta",
    "Without windows only: the centre of every face sinks (negative) or rises (positive)":
        "Solo senza finestre: il centro di ogni faccia rientra (negativo) o sporge (positivo)",
    "Single sheet or closed double shell": "Lamina singola o guscio doppio chiuso",
    "Shell only: size of the inner shell compared with the outer one":
        "Solo Guscio: grandezza del guscio interno rispetto a quello esterno",
    "Shell only: tunnel walls straight at 0, bowed into the material or into the hole":
        "Solo Guscio: pareti dei tunnel diritte a 0, curvate verso la materia o verso il foro",
    "Sheet only: thickness added towards the inside by the OrbisLab Solidify modifier (0 removes it)":
        "Solo Lamina: spessore aggiunto verso l'interno dal modificatore OrbisLab Solidify (0 lo rimuove)",
    "How many shapes nested one inside the other": "Quante forme una dentro l'altra",
    "Space between a layer and the next one inside it": "Spazio tra uno strato e quello successivo al suo interno",
    "Rotation of every inner layer around Z compared with the one outside it":
        "Rotazione di ogni strato interno attorno a Z rispetto a quello esterno",
    "Inner layers twist the other way: counter-rotating effect (needs Twist other than 0)":
        "Gli strati interni sono torti al contrario: effetto controrotante (richiede Torsione diversa da 0)",
    "Stretches (egg) or squashes (onion) the shape along Z":
        "Allunga (uovo) o schiaccia (cipolla) la forma lungo Z",
    "Points around every window: few give sharp corners, many give smooth outlines":
        "Punti attorno a ogni finestra: pochi danno angoli vivi, molti contorni lisci",
    "Rows of quads between window and cell border, and along the tunnel walls":
        "File di quadrilateri tra finestra e bordo della cella, e lungo le pareti dei tunnel",
    "Smooth or faceted shading": "Ombreggiatura liscia o a faccette",
    "Above this number of vertices the shape is no longer rebuilt in real time: use Build":
        "Oltre questo numero di vertici la forma non si ricostruisce più in tempo reale: usare Costruisci",
    "Above this number of vertices the shape is not built at all":
        "Oltre questo numero di vertici la forma non viene costruita",
    "4 faces, 4 vertices": "4 facce, 4 vertici",
    "8 faces, 6 vertices": "8 facce, 6 vertici",
    "6 faces, 8 vertices": "6 facce, 8 vertici",
    "20 faces, 12 vertices": "20 facce, 12 vertici",
    "12 faces, 20 vertices": "12 facce, 20 vertici",
    "No windows: the surface stays closed": "Nessuna finestra: la superficie resta chiusa",
    "A window in the middle of every face": "Una finestra al centro di ogni faccia",
    "A window around every vertex": "Una finestra attorno a ogni vertice",
    "A single surface without thickness": "Una sola superficie senza spessore",
    "A closed double shell with a tunnel for every window": "Un guscio doppio chiuso con un tunnel per ogni finestra",
    # catalog forms (names stay in English)
    "Triangular lace: face windows touching at the edge midpoints":
        "Pizzo triangolare: finestre sulle facce che si toccano ai punti medi degli spigoli",
    "Flat plates with a round window in every face": "Lastre piane con una finestra tonda in ogni faccia",
    "Windows twisted into pinwheels": "Finestre torte a girandola",
    "Closed icosahedron with sunken pyramidal faces": "Icosaedro chiuso con le facce scavate a piramide",
    "Flat double shell with a tunnel through every face": "Guscio doppio piano con un tunnel in ogni faccia",
    "Hollow truncated icosahedron with pentagonal tunnels": "Icosaedro troncato cavo con tunnel pentagonali",
    "Rounded vertex tunnels with bowed walls": "Tunnel arrotondati sui vertici con pareti curve",
    "Large star-shaped vertex tunnels": "Grandi tunnel a stella sui vertici",
    "Spherical shell with a round window in every face": "Guscio sferico con una finestra tonda in ogni faccia",
    "Spherical shell with round vertex pores": "Guscio sferico con pori tondi sui vertici",
    "Vertex windows so large that only ribs remain": "Finestre sui vertici così grandi che restano solo le costole",
    "Lantern with twisted windows": "Lanterna con finestre torte",
    "Three nested shells, turned and counter-twisted": "Tre gusci annidati, ruotati e torti in senso opposto",
    "Light dodecahedral cage with pillowed bars": "Gabbia leggera sul dodecaedro con barre imbottite",
    "Pillowed octahedron with eight portholes": "Ottaedro imbottito con otto oblò",
    "Twisted lantern stretched into an egg": "Lanterna torta allungata a uovo",
}


def _build():
    it = {}
    for msg, tr in _UI.items():
        it[(CTX, msg)] = tr
    for msg, tr in _TIPS.items():
        it[("*", msg)] = tr
    return {"it_IT": it}


translations_dict = _build()


def register():
    bpy.app.translations.register(__package__, translations_dict)


def unregister():
    bpy.app.translations.unregister(__package__)
