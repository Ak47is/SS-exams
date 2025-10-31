# Audio Files for IELTS Platform

This directory contains audio files used for Listening section questions.

## File Structure

```
audio/
├── listening-sample-001.mp3    # Sample listening audio for Fill in the Gaps
├── listening-sample-002.mp3    # Additional sample audio
└── README.md                   # This file
```

## Audio File Specifications

- **Format**: MP3
- **Sample Rate**: 44.1 kHz
- **Bitrate**: 128 kbps
- **Duration**: 30-60 seconds per file
- **Quality**: Clear, professional audio

## Usage

### In Question Data

```javascript
{
  id: 'listening-fill-gaps-001',
  type: 'listening_fill_in_gaps',
  payload: {
    audioUrl: '/audio/listening-sample-001.mp3',
    instructions: 'Complete the notes. Write ONE WORD AND/OR A NUMBER in each gap.',
    gaps: [
      {
        id: 'gap-1',
        gapNumber: 1,
        maxLength: 20,
        expectedAnswer: 'rectangular'
      }
    ],
    tableData: [...]
  }
}
```

## Creating Test Audio

### Option 1: Use Existing Audio Files
Place your MP3 files in this directory and reference them by filename.

### Option 2: Generate Test Audio
Use a text-to-speech service or audio editor to create test audio files.

### Option 3: Use Data URLs (Development Only)
For testing without actual audio files, use data URLs:

```javascript
const audioDataUrl = 'data:audio/mp3;base64,...';
```

## Testing

1. Place audio files in this directory
2. Update question data with correct audioUrl paths
3. Test in the exam interface
4. Verify audio plays correctly

## Notes

- Audio files should be optimized for web (compressed, reasonable file size)
- Use descriptive filenames for easy identification
- Keep audio files under 5MB for optimal performance
- Test audio playback across different browsers

