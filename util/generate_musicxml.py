#!/usr/bin/env python3
"""
Script to generate all key signature MusicXML files for the counterpoint app.
This creates MusicXML files based on the number of sharps/flats, since major and minor
scales with the same key signature share the same accidentals.
"""

from music21 import key, stream, clef
import os
import shutil

def create_key_signature_musicxml(sharps_flats, output_path):
    """Create a MusicXML file for the given number of sharps/flats."""
    try:
        # Create a key signature based on sharps/flats
        # Positive numbers = sharps, negative = flats
        if sharps_flats >= 0:
            # For sharps: C(0), G(1), D(2), A(3), E(4), B(5), F#(6), C#(7)
            sharp_keys = ['C', 'G', 'D', 'A', 'E', 'B', 'F#', 'C#']
            key_name = sharp_keys[min(sharps_flats, 7)]
        else:
            # For flats: F(-1), Bb(-2), Eb(-3), Ab(-4), Db(-5), Gb(-6), Cb(-7)
            flat_keys = ['F', 'Bb', 'Eb', 'Ab', 'Db', 'Gb', 'Cb']
            key_name = flat_keys[min(abs(sharps_flats) - 1, 6)]
        
        # Create key signature
        key_sig = key.Key(key_name)
        
        # Create a simple stream with treble clef and key signature
        # We need to add a note for OSMD to render, but we'll hide it with CSS
        from music21 import note, meter, layout
        s = stream.Stream()
        s.append(clef.TrebleClef())
        s.append(key_sig)
        # Don't append time signature - OSMD will still render without it
        # Add a rest instead of a note (less visually intrusive)
        r = note.Rest()
        r.duration.type = 'whole'
        s.append(r)
        
        # Generate MusicXML to temporary location
        temp_xml = s.write('musicxml')
        
        # Copy to final location
        shutil.copy2(temp_xml, output_path)
        
        # Clean up temporary file
        os.remove(temp_xml)
        
        print(f"[OK] Generated: {output_path} ({sharps_flats} sharps/flats)")
        return True
        
    except Exception as e:
        print(f"[FAIL] Failed to generate {sharps_flats} sharps/flats: {str(e)}")
        return False

def main():
    """Generate all key signature MusicXML files."""
    
    # Create key_sig_xmls directory if it doesn't exist
    musicxml_dir = '../key_sig_xmls'
    if not os.path.exists(musicxml_dir):
        os.makedirs(musicxml_dir)
    
    print("Generating key signature MusicXML files...")
    print("=" * 50)
    
    success_count = 0
    total_count = 0
    
    # Generate for all possible key signatures
    # Range from -7 (7 flats) to +7 (7 sharps)
    for sharps_flats in range(-7, 8):
        total_count += 1
        
        # Create filename based on sharps/flats
        if sharps_flats == 0:
            filename = "0_sharps_flats.xml"
            description = "C major / A minor (no accidentals)"
        elif sharps_flats > 0:
            filename = f"{sharps_flats}_sharps.xml"
            description = f"{sharps_flats} sharp{'s' if sharps_flats > 1 else ''}"
        else:
            filename = f"{abs(sharps_flats)}_flats.xml"
            description = f"{abs(sharps_flats)} flat{'s' if abs(sharps_flats) > 1 else ''}"
        
        output_path = os.path.join(musicxml_dir, filename)
        
        print(f"Generating {description}...")
        if create_key_signature_musicxml(sharps_flats, output_path):
            success_count += 1
    
    print("\n" + "=" * 50)
    print(f"Generation complete!")
    print(f"Successfully generated: {success_count}/{total_count} MusicXML files")
    print(f"Files saved to: {os.path.abspath(musicxml_dir)}")
    
    if success_count < total_count:
        print(f"WARNING: {total_count - success_count} files failed to generate")
    else:
        print("SUCCESS: All key signature MusicXML files generated successfully!")
    
    # Print mapping for reference
    print("\n" + "Key Signature Mapping:")
    print("-" * 30)
    key_mapping = {
        -7: "Cb major / Ab minor (7 flats)",
        -6: "Gb major / Eb minor (6 flats)",
        -5: "Db major / Bb minor (5 flats)",
        -4: "Ab major / F minor (4 flats)",
        -3: "Eb major / C minor (3 flats)",
        -2: "Bb major / G minor (2 flats)",
        -1: "F major / D minor (1 flat)",
        0: "C major / A minor (no accidentals)",
        1: "G major / E minor (1 sharp)",
        2: "D major / B minor (2 sharps)",
        3: "A major / F# minor (3 sharps)",
        4: "E major / C# minor (4 sharps)",
        5: "B major / G# minor (5 sharps)",
        6: "F# major / D# minor (6 sharps)",
        7: "C# major / A# minor (7 sharps)"
    }
    
    for sharps_flats, description in key_mapping.items():
        if sharps_flats == 0:
            filename = "0_sharps_flats.xml"
        elif sharps_flats > 0:
            filename = f"{sharps_flats}_sharps.xml"
        else:
            filename = f"{abs(sharps_flats)}_flats.xml"
        print(f"{filename:<20} -> {description}")

if __name__ == "__main__":
    main()
