/**
 * Reusable Key Signature Selector Component
 * 
 * Usage:
 * const selector = new KeySignatureSelector({
 *   container: document.getElementById('my-container'),
 *   onKeySignatureChange: (note, scale, musicXML) => { ... },
 *   showDisplay: true,
 *   defaultKey: 'C',
 *   defaultScale: 'major'
 * });
 */
class KeySignatureSelector {
    constructor(options = {}) {
        // Configuration
        this.container = options.container;
        this.onKeySignatureChange = options.onKeySignatureChange || (() => {});
        this.showDisplay = options.showDisplay !== false; // default true
        this.defaultKey = options.defaultKey || 'C';
        this.defaultScale = options.defaultScale || 'major';
        
        // State
        this.currentScale = this.defaultScale;
        this.selectedKey = null;
        this.osmd = null;
        
        // Scale definitions
        this.majorSharpScales = ['C', 'G', 'D', 'A', 'E', 'B', 'F#', 'C#'];
        this.majorFlatScales = ['F', 'Bb', 'Eb', 'Ab', 'Db', 'Gb', 'Cb'];
        this.minorSharpScales = ['A', 'E', 'B', 'F#', 'C#', 'G#', 'D#', 'A#'];
        this.minorFlatScales = ['D', 'G', 'C', 'F', 'Bb', 'Eb', 'Ab'];
        
        // Initialize
        this.init();
    }
    
    init() {
        if (!this.container) {
            throw new Error('KeySignatureSelector requires a container element');
        }
        
        this.createHTML();
        this.bindEvents();
        this.generateNoteButtons();
        
        // Auto-select default key
        setTimeout(() => {
            this.selectNote(this.defaultKey);
        }, 100);
    }
    
    createHTML() {
        const html = `
            <div class="key-signature-selector">
                ${this.showDisplay ? `
                    <div class="key-signature-container">
                        <div class="osmd-container" style="display: block;"></div>
                        <p class="no-selection" style="text-align: center; color: #666; font-weight: 300; display: none;">Select a key signature</p>
                    </div>
                ` : ''}
                
                <!-- Scale Type Buttons -->
                <div class="scale-button-row">
                    <button class="scale-button ${this.currentScale === 'major' ? 'active' : ''}" data-scale="major">Major</button>
                    <button class="scale-button ${this.currentScale === 'minor' ? 'active' : ''}" data-scale="minor">Minor</button>
                </div>
                
                <!-- Sharp Notes Row -->
                <div class="note-section">
                    <div class="button-row sharp-notes">
                        <!-- Sharp notes will be populated by JavaScript -->
                    </div>
                </div>
                
                <!-- Flat Notes Row -->
                <div class="note-section">
                    <div class="button-row flat-notes">
                        <!-- Flat notes will be populated by JavaScript -->
                    </div>
                </div>
            </div>
        `;
        
        this.container.innerHTML = html;
        
        // Get references to elements
        this.elements = {
            osmdContainer: this.container.querySelector('.osmd-container'),
            noSelection: this.container.querySelector('.no-selection'),
            scaleButtons: this.container.querySelectorAll('.scale-button'),
            sharpNotes: this.container.querySelector('.sharp-notes'),
            flatNotes: this.container.querySelector('.flat-notes')
        };
    }
    
    bindEvents() {
        // Scale button events
        this.elements.scaleButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                const scale = e.target.dataset.scale;
                this.selectScale(scale);
            });
        });
    }
    
    async selectScale(scale) {
        this.currentScale = scale;
        
        // Update scale button states
        this.elements.scaleButtons.forEach(btn => btn.classList.remove('active'));
        this.container.querySelector(`[data-scale="${scale}"]`).classList.add('active');
        
        // Generate note buttons for the selected scale
        this.generateNoteButtons();
        
        // Auto-select default key based on scale
        setTimeout(async () => {
            if (scale === 'major') {
                await this.selectNote('C');
            } else if (scale === 'minor') {
                await this.selectNote('A');
            }
        }, 100);
    }
    
    generateNoteButtons() {
        const sharpNotes = this.currentScale === 'major' ? this.majorSharpScales : this.minorSharpScales;
        const flatNotes = this.currentScale === 'major' ? this.majorFlatScales : this.minorFlatScales;
        
        // Clear existing buttons
        this.elements.sharpNotes.innerHTML = '';
        this.elements.flatNotes.innerHTML = '';
        
        // Create sharp note buttons
        sharpNotes.forEach(note => {
            const button = document.createElement('button');
            button.className = 'note-button';
            button.textContent = note;
            button.addEventListener('click', () => this.selectNote(note));
            this.elements.sharpNotes.appendChild(button);
        });
        
        // Create flat note buttons
        flatNotes.forEach(note => {
            const button = document.createElement('button');
            button.className = 'note-button';
            button.textContent = note;
            button.addEventListener('click', () => this.selectNote(note));
            this.elements.flatNotes.appendChild(button);
        });
    }
    
    async selectNote(note) {
        console.log('=== KeySignatureSelector: Note selected:', note, this.currentScale, '===');
        
        // Store the selected key
        this.selectedKey = note;
        
        // Remove active class from all note buttons
        const buttons = this.container.querySelectorAll('.note-button');
        buttons.forEach(btn => btn.classList.remove('active'));
        
        // Add active class to clicked button
        buttons.forEach(btn => {
            if (btn.textContent === note) {
                btn.classList.add('active');
            }
        });
        
        try {
            let musicXML = null;
            
            // Only fetch and display if showDisplay is enabled
            if (this.showDisplay && this.elements.osmdContainer) {
                // Show the OSMD container FIRST
                this.elements.osmdContainer.style.display = 'block';
                this.elements.noSelection.style.display = 'none';
                
                // Fetch MusicXML from the server
                console.log('Fetching MusicXML for', note, this.currentScale);
                const encodedNote = encodeURIComponent(note);
                console.log(`Loading key signature: ${note} ${this.currentScale} via /musicxml/${encodedNote}/${this.currentScale}`);
                const response = await fetch(`/musicxml/${encodedNote}/${this.currentScale}`);
                
                if (!response.ok) {
                    throw new Error(`Failed to fetch key signature: ${response.status} ${response.statusText} for ${note} ${this.currentScale}`);
                }
                
                musicXML = await response.text();
                
                if (!musicXML || musicXML.trim() === '') {
                    throw new Error(`Empty MusicXML received for ${note} ${this.currentScale}`);
                }
                
                // Initialize OSMD if not already done
                if (!this.osmd) {
                    this.osmd = new opensheetmusicdisplay.OpenSheetMusicDisplay(this.elements.osmdContainer, {
                        autoResize: false,
                        backend: 'svg',
                        drawTitle: false,
                        drawComposer: false,
                        drawCredits: false,
                        drawPartNames: false,
                        drawTimeSignatures: false,
                        drawMeasureNumbers: false,
                        coloringEnabled: true,
                        defaultColorNotehead: "#000000",
                        defaultColorStem: "#000000",
                        defaultColorRest: "#000000",
                        defaultColorLabel: "#000000"
                    });
                    console.log('OSMD initialized for KeySignatureSelector');
                } else {
                    // Clear the container before loading new content
                    this.elements.osmdContainer.innerHTML = '';
                    console.log('Cleared OSMD container');
                }
                
                // Load and render the MusicXML
                console.log('Loading MusicXML...');
                await this.osmd.load(musicXML);
                console.log('MusicXML loaded, now rendering...');
                this.osmd.zoom = 0.8; // Scale down to 80% size
                await this.osmd.render();
                console.log('OSMD rendered successfully');
            }
            
            // Call the callback function
            this.onKeySignatureChange(note, this.currentScale, musicXML);
            
            console.log('Selected:', note, this.currentScale, 'MusicXML loaded successfully');
            
        } catch (error) {
            console.error('Error loading key signature:', error);
            
            if (this.showDisplay && this.elements.noSelection) {
                // Show error message or fallback
                this.elements.noSelection.textContent = 'Error loading key signature';
                this.elements.noSelection.style.display = 'block';
            }
            
            // Still call the callback with the error
            this.onKeySignatureChange(note, this.currentScale, null, error);
        }
    }
    
    // Public methods
    getCurrentKey() {
        return this.selectedKey;
    }
    
    getCurrentScale() {
        return this.currentScale;
    }
    
    setKey(note, scale = null) {
        if (scale && scale !== this.currentScale) {
            this.selectScale(scale);
            setTimeout(() => this.selectNote(note), 100);
        } else {
            this.selectNote(note);
        }
    }
    
    destroy() {
        if (this.container) {
            this.container.innerHTML = '';
        }
        this.osmd = null;
    }
}

// // Export for use in other files
// if (typeof module !== 'undefined' && module.exports) {
//     module.exports = KeySignatureSelector;
// }
