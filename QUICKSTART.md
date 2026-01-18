# 🚀 Quick Start Guide: Connect to Local Langfuse

## Step 1: Get Your API Keys

1. **Open Langfuse** in your browser:
   ```
   http://localhost:3000
   ```

2. **Create an account** (first time only):
   - Click "Sign Up" or create account
   - Fill in your details

3. **Get API Keys**:
   - Go to **Settings** (gear icon) → **API Keys**
   - Click **"Create new API keys"**
   - Copy the **Public Key** (starts with `pk-lf-`)
   - Copy the **Secret Key** (starts with `sk-lf-`)

## Step 2: Update Your .env File

Edit the **.env** file with your actual keys:
   ```bash
   LANGFUSE_PUBLIC_KEY=pk-lf-YOUR-KEY-HERE
   LANGFUSE_SECRET_KEY=sk-lf-YOUR-KEY-HERE
   LANGFUSE_BASE_URL=http://localhost:3000
   NVIDIA_API_KEY=your-nvidia-key
   ```

## Step 3: Install Dependencies

```bash
pip install -e .
```

Or with uv:
```bash
uv pip install -e .
```

## Step 4: Run Your Script

```bash
python langchain_demo.py
```

## Step 5: View Traces

1. Go back to http://localhost:3000
2. Click on **"Traces"** in the left sidebar
3. You should see your trace with the cat joke!

---

## ✅ What We Changed

**langchain_demo.py**:
- ✅ Added `CallbackHandler` configuration pointing to `localhost:3000`
- ✅ Added environment variable loading with `python-dotenv`
- ✅ Configured to read API keys from `.env` file

**pyproject.toml**:
- ✅ Added `python-dotenv` dependency

**.env**:
- ✅ Created template for Langfuse and NVIDIA API keys

---

## 🔍 Troubleshooting

**"Authentication error"**:
- Make sure your API keys in `.env` are correct
- Check that Langfuse is running: `docker compose ps`

**"Connection refused"**:
- Verify Langfuse is accessible: `curl http://localhost:3000`
- Check if the container is healthy: `docker compose ps`

**"No traces showing up"**:
- Wait a few seconds and refresh the Langfuse UI
- Check the script ran without errors
- Verify the API keys match what's in the Langfuse UI

---

## 📚 Next Steps

- **Explore traces**: Click on a trace to see detailed execution flow
- **Add metadata**: Add tags, user IDs, or custom metadata to traces
- **Evaluate outputs**: Use Langfuse's scoring and evaluation features
- **Monitor costs**: Track token usage and costs per trace

Check out the [Langfuse documentation](https://langfuse.com/docs) for more advanced features!
