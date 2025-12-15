from flask import Flask, send_from_directory, Response, jsonify
from music21 import key, stream, clef, meter
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cantus_firmus import generate_cantus_firmus, scale_degree_to_note, get_note_names
import io


app = Flask(__name__)

@app.route("/")
def index():
    return send_from_directory('../pages', 'cf.html')

@app.route("/counterpoint")
def counterpoint():
    return send_from_directory('../pages', 'counterpoint.html')

@app.route("/style.css")
def css():
    return send_from_directory('..', 'style.css')

@app.route("/cantus_firmus.js")
def js():
    return send_from_directory('..', 'cantus_firmus.js')

@app.route("/components/<filename>")
def components(filename):
    return send_from_directory('../components', filename)

@app.route("/images/<filename>")
def images(filename):
    return send_from_directory('images', filename)

def get_key_signature_filename(note, scale_type):
    """Map a note and scale type to the corresponding MusicXML filename."""
    # Mapping of keys to their sharps/flats count
    # Major and minor keys that are relative share the same key signature
    major_keys = {
        'C': 0, 'G': 1, 'D': 2, 'A': 3, 'E': 4, 'B': 5, 'F#': 6, 'C#': 7,
        'F': -1, 'Bb': -2, 'Eb': -3, 'Ab': -4, 'Db': -5, 'Gb': -6, 'Cb': -7
    }
    minor_keys = {
        'A': 0, 'E': 1, 'B': 2, 'F#': 3, 'C#': 4, 'G#': 5, 'D#': 6, 'A#': 7,
        'D': -1, 'G': -2, 'C': -3, 'F': -4, 'Bb': -5, 'Eb': -6, 'Ab': -7
    }
    
    # Choose the correct mapping based on scale type
    if scale_type.lower() == 'major':
        key_to_sharps_flats = major_keys
    else:
        key_to_sharps_flats = minor_keys
    
    # Get the sharps/flats count for this key
    sharps_flats = key_to_sharps_flats.get(note, 0)
    
    # Generate filename
    if sharps_flats == 0:
        return "0_sharps_flats.xml"
    elif sharps_flats > 0:
        return f"{sharps_flats}_sharps.xml"
    else:
        return f"{abs(sharps_flats)}_flats.xml"

@app.route("/musicxml/<note>/<scale_type>")
def get_musicxml(note, scale_type):
    try:
        # URL decode the note (handles %23 -> # and other encoded characters)
        from urllib.parse import unquote
        decoded_note = unquote(note)
        
        # Get the appropriate MusicXML filename
        filename = get_key_signature_filename(decoded_note, scale_type)
        return send_from_directory('../key_sig_xmls', filename)
    except Exception as e:
        # Return a minimal MusicXML if file not found
        minimal_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<score-partwise version="3.1">
    <part-list>
        <score-part id="P1">
            <part-name>Music</part-name>
        </score-part>
    </part-list>
    <part id="P1">
        <measure number="1">
            <attributes>
                <divisions>1</divisions>
                <key>
                    <fifths>0</fifths>
                </key>
                <time>
                    <beats>4</beats>
                    <beat-type>4</beat-type>
                </time>
                <clef>
                    <sign>G</sign>
                    <line>2</line>
                </clef>
            </attributes>
        </measure>
    </part>
</score-partwise>'''
        return Response(minimal_xml, mimetype='application/xml')

@app.route("/note/<note>")
def select_note(note):
    # This route can be used for handling note selection via URL
    return send_from_directory('../pages', 'cf.html')

@app.route("/generate_cantus_firmus/<key_note>/<scale_type>")
def generate_cantus_firmus_route(key_note, scale_type):
    """Generate a cantus firmus and return both MusicXML and metadata."""
    try:
        from urllib.parse import unquote
        decoded_key = unquote(key_note)
        
        # Generate cantus firmus (scale degrees)
        cf_scale_degrees = generate_cantus_firmus(decoded_key, scale_type, length=8)
        
        # Convert to note names
        note_names = get_note_names(decoded_key, scale_type, cf_scale_degrees)
        
        # Create a music21 stream
        s = stream.Stream()
        
        # Add clef
        s.append(clef.TrebleClef())
        
        # Add key signature
        k = key.Key(decoded_key, scale_type)
        s.append(k)
        
        # Add time signature (4/4)
        s.append(meter.TimeSignature('4/4'))
        
        # Add notes
        for degree in cf_scale_degrees:
            n = scale_degree_to_note(decoded_key, scale_type, degree)
            n.duration.type = 'whole'
            s.append(n)
        
        # Generate MusicXML
        musicxml_bytes = s.write('musicxml')
        
        # Read the MusicXML file
        with open(musicxml_bytes, 'r', encoding='utf-8') as f:
            musicxml_content = f.read()
        
        # Clean up temp file
        import os
        os.remove(musicxml_bytes)
        
        # Return JSON with MusicXML and metadata
        return jsonify({
            'musicxml': musicxml_content,
            'scale_degrees': cf_scale_degrees,
            'note_names': note_names,
            'key': decoded_key,
            'scale_type': scale_type
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)