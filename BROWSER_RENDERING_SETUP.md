# Browser Rendering API Setup Guide

## Issue
Your current API token doesn't have "Browser Rendering" permissions, which is why you're getting a 401 error.

## Solution: Create a New API Token with Browser Rendering Permission

### Step-by-Step Instructions:

1. **Go to Cloudflare Dashboard**
   - Visit: https://dash.cloudflare.com

2. **Navigate to API Tokens**
   - Click your profile icon (bottom left)
   - Select "API Tokens"
   - Or go directly to: https://dash.cloudflare.com/profile/api-tokens

3. **Create a New Token**
   - Click "Create Token"
   - Choose "Create Custom Token" (or scroll down to Custom token)

4. **Configure Token Permissions**
   - **Token name**: "Browser Rendering Token" (or any name you prefer)
   - **Permissions**: Add the following scopes:
     - ✓ Browser Rendering → Edit
     - ✓ Account → Read (for account access)
   
5. **Set Account Resources**
   - Select "All accounts" or your specific account
   
6. **Set TTL (Time To Live)**
   - Choose appropriate expiration (e.g., 1 year)

7. **Create and Copy**
   - Click "Create Token"
   - Copy the token value (you'll only see it once!)

8. **Update .env File**
   - Open `.env` in your editor
   - Replace `CLOUDFLARE_API_TOKEN` with your new token:
     ```
     CLOUDFLARE_API_TOKEN=your_new_token_here
     ```

9. **Verify the Token**
   - Run the diagnostic script:
     ```bash
     source venv/bin/activate
     python3 tests/diagnose_api.py
     ```
   - You should see ✓ for all tests

### Troubleshooting

If you still get 401 errors:
- Make sure you selected "Browser Rendering → Edit" permission
- Verify the token is correctly copied in `.env`
- Try creating a new token with all permissions as a test

### Once Browser Rendering is Enabled

You can test with:
```bash
source venv/bin/activate
python3 tests/test_real_api.py
```

Or run the full pipeline:
```bash
source venv/bin/activate
python3 -m backend.pipeline
```
