# KeySignatureSelector Component

A reusable JavaScript component for selecting key signatures with visual display.

## Usage

### Basic Usage

```html
<!-- Include the component script -->
<script src="components/KeySignatureSelector.js"></script>

<!-- Create a container for the component -->
<div id="my-key-selector"></div>

<script>
// Initialize the component
const selector = new KeySignatureSelector({
    container: document.getElementById('my-key-selector'),
    onKeySignatureChange: (note, scale, musicXML) => {
        console.log(`Selected: ${note} ${scale}`);
    }
});
</script>
```

### Configuration Options

```javascript
const selector = new KeySignatureSelector({
    container: document.getElementById('container'),     // Required: DOM element
    onKeySignatureChange: callback,                     // Optional: function called when selection changes
    showDisplay: true,                                  // Optional: show visual key signature (default: true)
    defaultKey: 'C',                                   // Optional: initial key (default: 'C')
    defaultScale: 'major'                              // Optional: initial scale (default: 'major')
});
```

### API Methods

```javascript
// Get current selection
const currentKey = selector.getCurrentKey();        // Returns: 'C', 'G', etc.
const currentScale = selector.getCurrentScale();    // Returns: 'major' or 'minor'

// Programmatically set key
selector.setKey('F#', 'minor');

// Clean up when done
selector.destroy();
```

### Callback Function

The `onKeySignatureChange` callback receives:
- `note` (string): The selected note ('C', 'F#', 'Bb', etc.)
- `scale` (string): The selected scale ('major' or 'minor')  
- `musicXML` (string): The MusicXML content for the key signature (if showDisplay is true)
- `error` (Error): Any error that occurred (4th parameter, only if there was an error)

### Multiple Instances

You can create multiple independent key signature selectors:

```javascript
// Cantus Firmus selector with display
const cfSelector = new KeySignatureSelector({
    container: document.getElementById('cf-key-selector'),
    showDisplay: true,
    onKeySignatureChange: (note, scale) => {
        console.log('CF Key:', note, scale);
    }
});

// Counterpoint selector without display (just buttons)
const cpSelector = new KeySignatureSelector({
    container: document.getElementById('cp-key-selector'),
    showDisplay: false,
    defaultKey: 'A',
    defaultScale: 'minor',
    onKeySignatureChange: (note, scale) => {
        console.log('CP Key:', note, scale);
    }
});
```

## Dependencies

- OpenSheetMusicDisplay (for visual display)
- A Flask backend with `/musicxml/<note>/<scale>` endpoint
