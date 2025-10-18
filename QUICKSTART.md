# Quick Start Guide

Get your Novelist's Assistant up and running in 5 minutes!

## Prerequisites Check

```bash
# Check Python version (need 3.11+)
python3 --version

# Check Node.js version (need 20+)
node --version

# Check npm
npm --version
```

## Step 1: Get Your Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key (you'll need it in Step 3)

## Step 2: Clone and Setup

```bash
# If you're already in the project directory, skip to backend setup
cd novelist-assistant
```

## Step 3: Backend Setup (2 minutes)

```bash
# Navigate to backend
cd backend

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your API key
# Use your favorite editor (nano, vim, code, etc.)
nano .env
# Replace 'your_gemini_api_key_here' with your actual key
# Save and exit (Ctrl+X, then Y, then Enter in nano)
```

## Step 4: Frontend Setup (1 minute)

Open a NEW terminal window/tab:

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Create .env file (optional, defaults work)
cp .env.example .env
```

## Step 5: Run the Application

### Terminal 1 - Backend:
```bash
cd backend
source venv/bin/activate  # If not already activated
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

### Terminal 2 - Frontend:
```bash
cd frontend
npm run dev
```

You should see:
```
  VITE v5.0.11  ready in XXX ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

## Step 6: Open the Application

Open your browser and go to: [http://localhost:5173](http://localhost:5173)

## First Time Usage

1. **Create a Project**: Click "New Project" button in the header
2. **Enter Your Story Concept**: In the right panel chat, type your story idea
   - Example: "A boy builds a micro-surveillance drone to sell drugs for his mother's cancer treatment"
3. **Start Answering Questions**: The AI will generate questions about your story
4. **Generate Source of Truth**: After answering questions, click "Generate Source of Truth"
5. **Start Drafting**: Switch to drafting mode and create your first chapter!

## Troubleshooting

### Backend won't start
- **Error: "No module named 'app'"**
  - Make sure you're in the `backend` directory
  - Virtual environment is activated
  
- **Error: "Invalid API key"**
  - Check your `.env` file has the correct API key
  - No quotes around the key
  - No extra spaces

### Frontend won't start
- **Error: "Cannot find module"**
  - Delete `node_modules` and run `npm install` again
  
- **Port 5173 already in use**
  - Kill the process: `lsof -ti:5173 | xargs kill -9` (Mac/Linux)
  - Or change port in `vite.config.js`

### Can't connect to backend
- Make sure backend is running on port 8000
- Check `frontend/.env` has correct `VITE_API_URL`
- Try: `curl http://localhost:8000/health`

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [API Documentation](http://localhost:8000/docs) when backend is running
- Explore the example workflows in the README

## Need Help?

- Check the [Troubleshooting](#troubleshooting) section above
- Review the full README.md
- Check backend logs in Terminal 1
- Check browser console (F12) for frontend errors

Happy writing! 📝✨
