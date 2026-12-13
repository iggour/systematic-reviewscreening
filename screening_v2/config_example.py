# Copy to config.py. Do not commit config.py.
# The API key can also be given as an environment variable (DEEPSEEK_API_KEY / GEMINI_API_KEY) instead of here.
PROVIDER = 'deepseek'          # 'deepseek' or 'gemini'
MODEL_NAME = 'deepseek-flash'  # DeepSeek-V4.1-Flash; record the exact model name and run dates in Methods
DEEPSEEK_API_KEY = ''          # https://platform.deepseek.com/api_keys
GEMINI_API_KEY = ''
WORKERS = 16                   # parallel requests (DeepSeek); Gemini runs sequentially at REQUESTS_PER_MINUTE
OFFPEAK_ONLY = True            # DeepSeek: pause automatically during peak hours (01-04, 06-10 UTC, Mon-Fri)
REQUESTS_PER_MINUTE = 10       # Gemini only
TEST_MODE = False              # True = screen only TEST_COUNT records
TEST_COUNT = 5
