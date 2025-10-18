# Text-to-Speech (TTS) Setup Guide

The Novelist's Assistant now includes Text-to-Speech functionality, allowing the AI to respond with voice using Google Cloud Text-to-Speech API.

## Features

- ✅ AI responses spoken aloud automatically
- ✅ Toggle TTS on/off per project
- ✅ Replay any AI message
- ✅ Natural-sounding Neural2 voices
- ✅ Automatic audio playback

## Prerequisites

### 1. Google Cloud Account

You need a Google Cloud account with Text-to-Speech API enabled.

### 2. Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Note your Project ID

### 3. Enable Text-to-Speech API

1. In Google Cloud Console, go to **APIs & Services** > **Library**
2. Search for "Cloud Text-to-Speech API"
3. Click **Enable**

### 4. Create Service Account

1. Go to **IAM & Admin** > **Service Accounts**
2. Click **Create Service Account**
3. Name it (e.g., "novelist-assistant-tts")
4. Grant role: **Cloud Text-to-Speech User**
5. Click **Done**

### 5. Create Service Account Key

1. Click on your service account
2. Go to **Keys** tab
3. Click **Add Key** > **Create new key**
4. Choose **JSON** format
5. Download the key file
6. Save it securely (e.g., `service-account-key.json`)

## Backend Setup

### 1. Install Dependencies

The TTS package is already in requirements.txt:

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

Edit your `.env` file:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
CHROMA_PERSIST_DIRECTORY=./chroma_db
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

**Important**: Use absolute path for `GOOGLE_APPLICATION_CREDENTIALS`

Example:
```bash
# Linux/Mac
GOOGLE_APPLICATION_CREDENTIALS=/home/user/novelist-assistant/backend/service-account-key.json

# Windows
GOOGLE_APPLICATION_CREDENTIALS=C:\Users\YourName\novelist-assistant\backend\service-account-key.json
```

### 3. Verify Setup

Start the backend and check logs:

```bash
uvicorn app.main:app --reload
```

If TTS is configured correctly, you won't see any errors. If misconfigured, the app will still work but TTS will be disabled.

## Frontend Setup

No additional setup needed! The frontend automatically handles audio playback.

## Usage

### Toggle TTS

1. Open the application
2. In the right panel (AI Chat), look for the speaker icon in the header
3. Click to toggle TTS on/off
   - 🔊 Blue icon = TTS enabled
   - 🔇 Gray icon = TTS disabled

### Automatic Playback

When TTS is enabled:
- AI responses are automatically spoken
- Audio plays as soon as the response arrives
- Only one audio plays at a time

### Replay Messages

Click the small speaker icon (🔊) next to any AI message to replay it.

## Voice Configuration

### Default Voice

The system uses `en-US-Neural2-C` by default, which is a neutral, natural-sounding voice.

### Customize Voice

Edit `backend/app/services/gemini_service.py`:

```python
voice = texttospeech.VoiceSelectionParams(
    language_code="en-US",  # Change language
    name="en-US-Neural2-C",  # Change voice
    ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL  # MALE, FEMALE, NEUTRAL
)
```

### Available Voices

See [Google Cloud TTS Voices](https://cloud.google.com/text-to-speech/docs/voices) for all options.

Popular choices:
- `en-US-Neural2-A` - Male voice
- `en-US-Neural2-C` - Neutral voice (default)
- `en-US-Neural2-F` - Female voice
- `en-GB-Neural2-A` - British English
- `en-AU-Neural2-A` - Australian English

### Adjust Speech Rate and Pitch

Edit `backend/app/services/gemini_service.py`:

```python
audio_config = texttospeech.AudioConfig(
    audio_encoding=texttospeech.AudioEncoding.MP3,
    speaking_rate=1.0,  # 0.25 to 4.0 (1.0 = normal)
    pitch=0.0           # -20.0 to 20.0 (0.0 = normal)
)
```

## Troubleshooting

### TTS Not Working

**Check 1: Service Account Key**
```bash
# Verify file exists
ls -l /path/to/service-account-key.json

# Check environment variable
echo $GOOGLE_APPLICATION_CREDENTIALS
```

**Check 2: API Enabled**
- Go to Google Cloud Console
- Check that Text-to-Speech API is enabled
- Check billing is enabled (free tier available)

**Check 3: Permissions**
- Service account has "Cloud Text-to-Speech User" role
- Key file is readable by the application

**Check 4: Backend Logs**
```bash
# Look for TTS-related errors
tail -f backend.log
```

### Audio Not Playing in Browser

**Check 1: Browser Support**
- Modern browsers required (Chrome, Firefox, Safari, Edge)
- Audio autoplay must be allowed

**Check 2: Browser Console**
```
F12 > Console tab
Look for audio-related errors
```

**Check 3: Audio Format**
- MP3 format is used (widely supported)
- Check browser audio settings

### "TTS not available" Message

This means the Google Cloud TTS package isn't installed or configured:

```bash
# Reinstall dependencies
cd backend
pip install --upgrade google-cloud-texttospeech

# Verify installation
python -c "from google.cloud import texttospeech; print('TTS OK')"
```

## Cost Considerations

### Google Cloud TTS Pricing

- **Free Tier**: 1 million characters per month (WaveNet/Neural2 voices: 0-1M characters)
- **After Free Tier**: $16 per 1 million characters (Neural2 voices)

### Typical Usage

- Average AI response: 100-200 characters
- 1 million characters ≈ 5,000-10,000 responses
- Free tier is generous for personal use

### Monitor Usage

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to **Billing** > **Reports**
3. Filter by "Cloud Text-to-Speech API"

### Reduce Costs

1. **Disable TTS when not needed**: Click the speaker icon to toggle off
2. **Use Standard voices**: Edit code to use Standard instead of Neural2 (cheaper but less natural)
3. **Limit response length**: Shorter responses = less cost

## Advanced Configuration

### Multiple Languages

Support multiple languages by detecting user input:

```python
# In gemini_service.py
async def text_to_speech(self, text: str, language_code: str = "en-US"):
    # Auto-detect language or use parameter
    pass
```

### Voice Profiles

Create different voices for different contexts:

```python
# Worldbuilding: Neutral voice
# Drafting: More expressive voice
# Questions: Inquisitive tone
```

### Streaming Audio

For long responses, consider streaming audio in chunks (advanced).

## Fallback Behavior

If TTS is not configured or fails:
- ✅ Application continues to work normally
- ✅ Text responses still appear
- ✅ No audio playback
- ✅ No errors shown to user

## Testing TTS

### Quick Test

1. Start the application
2. Create a new project
3. Enter a story concept
4. Check if the first question is spoken
5. Toggle TTS off/on to verify control

### Manual Test

```python
# In Python console
from google.cloud import texttospeech

client = texttospeech.TextToSpeechClient()
synthesis_input = texttospeech.SynthesisInput(text="Hello, this is a test.")
voice = texttospeech.VoiceSelectionParams(
    language_code="en-US",
    name="en-US-Neural2-C"
)
audio_config = texttospeech.AudioConfig(
    audio_encoding=texttospeech.AudioEncoding.MP3
)

response = client.synthesize_speech(
    input=synthesis_input,
    voice=voice,
    audio_config=audio_config
)

with open("test.mp3", "wb") as out:
    out.write(response.audio_content)
    print("Audio saved to test.mp3")
```

## Security Best Practices

### Protect Service Account Key

1. **Never commit to Git**:
   ```bash
   # Add to .gitignore
   echo "service-account-key.json" >> .gitignore
   ```

2. **Restrict permissions**:
   ```bash
   chmod 600 service-account-key.json
   ```

3. **Use environment variables**: Never hardcode paths

4. **Rotate keys regularly**: Create new keys every 90 days

5. **Limit scope**: Only grant Text-to-Speech User role

### Production Deployment

For production, use:
- **Google Cloud Secret Manager** for key storage
- **Workload Identity** for GKE deployments
- **IAM roles** instead of service account keys

## Support

### Issues

If you encounter problems:
1. Check this guide
2. Review backend logs
3. Check browser console
4. Verify Google Cloud setup
5. Test with manual script above

### Resources

- [Google Cloud TTS Documentation](https://cloud.google.com/text-to-speech/docs)
- [Voice Samples](https://cloud.google.com/text-to-speech/docs/voices)
- [Pricing Calculator](https://cloud.google.com/products/calculator)
- [API Reference](https://cloud.google.com/text-to-speech/docs/reference/rest)

## Summary

✅ **Setup Steps**:
1. Enable Google Cloud TTS API
2. Create service account with TTS role
3. Download JSON key
4. Set `GOOGLE_APPLICATION_CREDENTIALS` in `.env`
5. Restart backend

✅ **Usage**:
- Toggle TTS with speaker icon
- Audio plays automatically
- Replay any message

✅ **Cost**:
- Free tier: 1M characters/month
- Typical usage: Well within free tier

✅ **Fallback**:
- Works without TTS
- No errors if not configured
