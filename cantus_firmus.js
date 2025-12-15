import KeySignatureSelector from './components/KeySignatureSelector.js';
// Key signature selector instance
let keySignatureSelector = null;
let selectedKey = null;
let currentScale = null;
let cfOsmd = null; // Separate OSMD instance for cantus firmus

async function generateCantusFirmus() {
    console.log('=== Generate Cantus Firmus clicked ===');
    
    if (!keySignatureSelector || !keySignatureSelector.getCurrentKey()) {
        alert('Please select a key signature first');
        return;
    }
    
    const selectedKey = keySignatureSelector.getCurrentKey();
    const currentScale = keySignatureSelector.getCurrentScale();
    
    try {
        // Show loading state
        const container = document.getElementById('cantus-firmus-container');
        const musicDisplay = document.getElementById('cf-music-display');
        musicDisplay.innerHTML = '<p style="color: #666;">Generating cantus firmus...</p>';
        container.style.display = 'block';
        
        // Fetch generated cantus firmus from backend
        console.log('Fetching cantus firmus for', selectedKey, currentScale);
        const encodedKey = encodeURIComponent(selectedKey);
        const response = await fetch(`/generate_cantus_firmus/${encodedKey}/${currentScale}`);
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        console.log('Received data:', data);
        
        // Display note names and scale degrees
        document.getElementById('note-names-display').textContent = data.note_names.join('  ');
        document.getElementById('scale-degrees-display').textContent = data.scale_degrees.join('  ');
        
        // Clear the music display container
        musicDisplay.innerHTML = '';
        
        // Initialize OSMD for cantus firmus if not already done
        if (!cfOsmd) {
            cfOsmd = new opensheetmusicdisplay.OpenSheetMusicDisplay(musicDisplay, {
                autoResize: false,
                backend: 'svg',
                drawTitle: false,
                drawComposer: false,
                drawCredits: false,
                drawPartNames: false,
                drawMeasureNumbers: false,
                coloringEnabled: true,
                defaultColorNotehead: "#000000",
                defaultColorStem: "#000000"
            });
            console.log('CF OSMD initialized');
        } else {
            musicDisplay.innerHTML = '';
            console.log('Cleared CF music display');
        }
        
        // Load and render the MusicXML
        console.log('Loading MusicXML...');
        await cfOsmd.load(data.musicxml);
        console.log('MusicXML loaded, rendering...');
        cfOsmd.zoom = 0.6; // Scale down to 60% size for cantus firmus
        await cfOsmd.render();
        console.log('Cantus firmus rendered successfully');
        
    } catch (error) {
        console.error('Error generating cantus firmus:', error);
        alert('Error generating cantus firmus: ' + error.message);
        
        const musicDisplay = document.getElementById('cf-music-display');
        musicDisplay.innerHTML = '<p style="color: #cc0000;">Error generating cantus firmus</p>';
    }
}

// Initialize the key signature selector component on page load
document.addEventListener('DOMContentLoaded', function() {
    const container = document.getElementById('key-signature-selector-container');
    
    if (container) {
        keySignatureSelector = new KeySignatureSelector({
            container: container,
            showDisplay: true,
            defaultKey: 'C',
            defaultScale: 'major',
            onKeySignatureChange: (note, scale, musicXML, error) => {
                if (error) {
                    console.error('Key signature change error:', error);
                } else {
                    console.log('Key signature changed to:', note, scale);
                    // Update the global selectedKey for compatibility
                    selectedKey = note;
                }
            }
        });
    }
});




