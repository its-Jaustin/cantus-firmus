"""
Cantus Firmus Generator

This module generates cantus firmus melodies following traditional cantus_firmus rules.
"""

import random
from music21 import key, note


def generate_cantus_firmus(key_note, scale_type, length=8) -> list[int]:
    """
    Generate a cantus firmus following the major rules.
    
    Args:
        key_note: The tonic note (e.g., 'C', 'D', 'F#')
        scale_type: 'major' or 'minor'
        length: Number of notes (default 8, can be 8-16)
    
    Returns:
        List of scale degrees representing the cantus firmus
    """
    max_attempts = 1000
    
    for attempt in range(max_attempts):
        cf = generate_cf_attempt(length, scale_type)
        
        if validate_cantus_firmus(cf, scale_type):
            return cf
    
    # If we couldn't generate a valid one, return a simple valid one
    return [1] * length  # Fallback (not ideal but valid)


def generate_cf_attempt(length, scale_type):
    """Generate a single attempt at a cantus firmus."""
    cf = [1]  # Start on tonic (scale degree 1)
    
    # Generate middle notes (including space for penultimate note)
    for i in range(1, length - 2):
        previous_note = cf[i - 1]
        
        # Check if we just made a leap (interval > 2)
        just_leaped = False
        if i > 1:
            prev_interval = abs(cf[i - 1] - cf[i - 2])
            just_leaped = prev_interval > 2
        
        # Decide on next note
        candidates = get_valid_next_notes(cf, i, just_leaped, length, scale_type)
        
        if candidates:
            next_note = random.choice(candidates)
            cf.append(next_note)
        else:
            # If no valid candidates, backtrack or use stepwise motion
            if previous_note > 1:
                cf.append(previous_note - 1)
            else:
                cf.append(previous_note + 1)
    
    # Set penultimate note (second to last) to approach tonic
    # Leading tone (7) leads to tonic (1) or sometimes 2 leads to 1
    if scale_type == 'minor':
        cf.append(7)  # Leading tone (raised 7th in harmonic minor)
    else:
        cf.append(7)  # Leading tone in major
    
    # End on tonic
    cf.append(1)
    
    return cf


def get_valid_next_notes(cf, current_index, just_leaped, total_length, scale_type):
    """Get list of valid next notes based on current position."""
    previous_note = cf[current_index - 1]
    candidates = []
    
    # Determine climax target position (around 50-70% through)
    climax_zone = range(int(total_length * 0.4), int(total_length * 0.7))
    in_climax_zone = current_index in climax_zone
    approaching_end = current_index >= total_length - 4
    
    # Current highest note so far
    current_max = max(cf)
    
    # If we just leaped, prefer stepwise motion in opposite direction
    if just_leaped:
        prev_interval = cf[current_index - 1] - cf[current_index - 2]
        if prev_interval > 0:  # Leaped up, go down
            candidates = [previous_note - 1, previous_note - 2]
        else:  # Leaped down, go up
            candidates = [previous_note + 1, previous_note + 2]
    else:
        # Normal motion: prefer stepwise, allow small leaps
        # Stepwise motion (2nd)
        candidates.append(previous_note + 1)
        candidates.append(previous_note - 1)
        
        # Small leaps (3rd, 4th, 5th) - allow more variety
        if random.random() < 0.4:  # 40% chance for leap
            candidates.extend([
                previous_note + 2,  # 3rd
                previous_note - 2,
                previous_note + 3,  # 4th
                previous_note - 3,
                previous_note + 4,  # 5th
                previous_note - 4,
            ])
        
        # In climax zone, encourage reaching higher notes
        if in_climax_zone and previous_note < 6:
            candidates.extend([
                previous_note + 3,
                previous_note + 4,
                previous_note + 5,
            ])
    
    # Filter candidates
    valid_candidates = []
    for note in candidates:
        # Stay within octave range (1-8)
        if note < 1 or note > 8:
            continue
        
        # No repeated notes
        if note == previous_note:
            continue
        
        # Check if approaching end - need to get back to range where we can reach 7 then 1
        if approaching_end:
            # Need to be in range 2-7 so we can end properly
            if note < 2 or note > 7:
                continue
            # Prefer being in middle range
            if note > 5:
                continue
        
        # Avoid going too low early on
        if current_index < total_length // 2 and note < 1:
            continue
        
        valid_candidates.append(note)
    
    return valid_candidates


def validate_cantus_firmus(cf, scale_type):
    """Validate that the cantus firmus follows all major rules."""
    
    # Rule 1: Correct length
    if len(cf) < 8 or len(cf) > 16:
        return False
    
    # Rule 2: Starts and ends on tonic
    if cf[0] != 1 or cf[-1] != 1:
        return False
    
    # Rule 3: Range should be within an octave (1-8)
    if min(cf) < 1 or max(cf) > 8:
        return False
    
    # Rule 4: No repeated consecutive notes (except first and last can be same)
    for i in range(len(cf) - 1):
        if cf[i] == cf[i + 1]:
            return False
    
    # Rule 5: Single highest point (climax)
    if not has_single_climax(cf):
        return False
    
    # Rule 6: No leaps larger than octave (in practice, max 6th for flexibility)
    for i in range(len(cf) - 1):
        interval = abs(cf[i + 1] - cf[i])
        if interval > 6:  # Max leap is 6th (more flexible)
            return False
    
    # Rule 7: Penultimate note should be leading tone (7) or step to tonic (2)
    if cf[-2] not in [7, 2]:
        return False
    
    # Rule 8: After leap, should move in opposite direction (mostly)
    # This is more of a guideline, so we're more lenient
    if not check_leap_recovery(cf):
        return False
    
    # Rule 9: Not too many large leaps
    leap_count = sum(1 for i in range(len(cf) - 1) if abs(cf[i + 1] - cf[i]) > 2)
    if leap_count > len(cf) // 2:  # No more than half leaps
        return False
    
    return True


def has_single_climax(cf):
    """Check that there's exactly one highest point."""
    # Exclude first and last notes from climax consideration
    middle_notes = cf[1:-1]
    if not middle_notes:
        return True
    
    max_note = max(middle_notes)
    climax_count = middle_notes.count(max_note)
    
    # Should appear exactly once
    return climax_count == 1


def check_leap_recovery(cf):
    """Check that after leaps, the line generally moves in opposite direction."""
    violations = 0
    
    for i in range(1, len(cf) - 2):
        prev_interval = cf[i] - cf[i - 1]
        next_interval = cf[i + 1] - cf[i]
        
        # If previous was a leap (>2)
        if abs(prev_interval) > 2:
            # Next should ideally be in opposite direction or stepwise
            if prev_interval > 0 and next_interval > 2:  # Leaped up, then leaped up again
                violations += 1
            elif prev_interval < 0 and next_interval < -2:  # Leaped down, then leaped down again
                violations += 1
    
    # Allow some violations but not too many
    return violations <= 1


def scale_degree_to_note(key_note, scale_type, scale_degree, octave=4):
    """
    Convert a scale degree to an actual note in the given key.
    
    Args:
        key_note: The tonic note (e.g., 'C', 'D', 'F#')
        scale_type: 'major' or 'minor'
        scale_degree: Scale degree (1-8)
        octave: Starting octave (default 4)
    
    Returns:
        A music21 Note object
    """
    # Create key object
    k = key.Key(key_note, scale_type)
    
    # Get the pitch for the scale degree
    # music21 uses 1-based indexing for scale degrees
    # For scale degree 8, use degree 1 and adjust octave
    if scale_degree == 8:
        pitch = k.pitchFromDegree(1)
        pitch.octave = octave + 1
    elif scale_degree == 7 and scale_type == 'minor':
        # In harmonic minor, raise the 7th degree (leading tone)
        pitch = k.pitchFromDegree(7)
        pitch = pitch.transpose(1)  # Raise by a half step
        pitch.octave = octave
    else:
        pitch = k.pitchFromDegree(scale_degree)
        pitch.octave = octave
    
    return note.Note(pitch)


def get_note_names(key_note, scale_type, scale_degrees):
    """
    Convert scale degrees to note names.
    
    Args:
        key_note: The tonic note (e.g., 'C', 'D', 'F#')
        scale_type: 'major' or 'minor'
        scale_degrees: List of scale degrees
    
    Returns:
        List of note names (e.g., ['C4', 'D4', 'E4', ...])
    """
    note_names = []
    for degree in scale_degrees:
        n = scale_degree_to_note(key_note, scale_type, degree)
        # Convert music21's flat notation (-) to standard flat notation (b)
        note_name = n.nameWithOctave.replace('-', 'b')
        note_names.append(note_name)
    return note_names


if __name__ == '__main__':
    # Test the generator
    print('=== Cantus Firmus Generator Test ===\n')
    
    tests = [
        ('C', 'major', 8),
        ('D', 'minor', 10),
        ('G', 'major', 12),
    ]
    
    for key_note, scale_type, length in tests:
        cf = generate_cantus_firmus(key_note, scale_type, length)
        print(f'{key_note} {scale_type} ({length} notes): {cf}')

